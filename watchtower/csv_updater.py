"""
SAM.gov CSV Updater
Automatically downloads the latest Contract Opportunities CSV and merges with local file
"""

import os
import sys
import csv
import requests
from datetime import datetime
from pathlib import Path
import shutil
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("csv_updater.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("CSVUpdater")


class SAMCSVUpdater:
    """
    Downloads latest Contract Opportunities CSV from SAM.gov and merges with local file.
    """

    def __init__(self, local_csv_path=None):
        """
        Initialize the CSV updater.

        Args:
            local_csv_path: Path to local CSV file (default: docs/ContractOpportunitiesFullCSV.csv)
        """
        if local_csv_path is None:
            self.local_csv_path = Path("docs/ContractOpportunitiesFullCSV.csv")
        else:
            self.local_csv_path = Path(local_csv_path)

        # SAM.gov download URL
        self.sam_download_url = "https://sam.gov/data-services/Contract%20Opportunities/datagov?privacy=Public"

        # Backup and temp directories
        self.backup_dir = Path("backups")
        self.temp_dir = Path("temp")

        # Create directories if they don't exist
        self.backup_dir.mkdir(exist_ok=True)
        self.temp_dir.mkdir(exist_ok=True)

        logger.info(f"Initialized CSV Updater")
        logger.info(f"Local CSV: {self.local_csv_path}")
        logger.info(f"SAM.gov URL: {self.sam_download_url}")

    def download_latest_csv(self):
        """
        Download the latest CSV from SAM.gov.

        Returns:
            Path to downloaded file or None if failed
        """
        logger.info("=" * 80)
        logger.info("Starting SAM.gov CSV download...")
        logger.info("=" * 80)

        temp_file = self.temp_dir / f"sam_download_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

        try:
            logger.info(f"Downloading from: {self.sam_download_url}")
            logger.info("This may take several minutes for large files...")

            # Download with streaming to handle large files
            response = requests.get(
                self.sam_download_url,
                stream=True,
                timeout=300  # 5 minute timeout
            )
            response.raise_for_status()

            # Get file size if available
            total_size = int(response.headers.get('content-length', 0))
            logger.info(f"Download size: {total_size / 1024 / 1024:.2f} MB")

            # Write to temp file
            downloaded = 0
            chunk_size = 8192

            with open(temp_file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)

                        # Log progress every 10 MB
                        if total_size > 0 and downloaded % (10 * 1024 * 1024) < chunk_size:
                            progress = (downloaded / total_size) * 100
                            logger.info(f"Progress: {progress:.1f}% ({downloaded / 1024 / 1024:.1f} MB)")

            logger.info(f"✓ Download complete: {temp_file}")
            logger.info(f"  File size: {temp_file.stat().st_size / 1024 / 1024:.2f} MB")

            return temp_file

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ Download failed: {e}")
            return None
        except Exception as e:
            logger.error(f"✗ Unexpected error during download: {e}")
            return None

    def load_csv_records(self, csv_path, encoding='utf-8-sig'):
        """
        Load CSV records into memory.

        Args:
            csv_path: Path to CSV file
            encoding: File encoding (default: utf-8-sig for BOM handling)

        Returns:
            tuple: (header, records as list of dicts, notice_id set)
        """
        logger.info(f"Loading CSV: {csv_path}")

        try:
            with open(csv_path, 'r', encoding=encoding, errors='replace') as f:
                reader = csv.DictReader(f)
                header = reader.fieldnames
                records = list(reader)

                # Extract Notice IDs for deduplication
                notice_ids = {row.get('NoticeId') or row.get('Notice ID') for row in records if row.get('NoticeId') or row.get('Notice ID')}

                logger.info(f"  Loaded {len(records):,} records")
                logger.info(f"  Unique Notice IDs: {len(notice_ids):,}")

                return header, records, notice_ids

        except Exception as e:
            logger.error(f"✗ Failed to load CSV: {e}")
            raise

    def merge_csv_files(self, downloaded_file):
        """
        Merge downloaded CSV with local CSV, adding only new records.

        Args:
            downloaded_file: Path to downloaded CSV file

        Returns:
            dict: Statistics about the merge (added, skipped, total)
        """
        logger.info("=" * 80)
        logger.info("Merging downloaded CSV with local file...")
        logger.info("=" * 80)

        stats = {
            'downloaded_total': 0,
            'local_total': 0,
            'new_records': 0,
            'duplicates_skipped': 0,
            'final_total': 0
        }

        try:
            # Load downloaded CSV
            logger.info("\n[1] Loading downloaded CSV...")
            down_header, down_records, down_notice_ids = self.load_csv_records(downloaded_file)
            stats['downloaded_total'] = len(down_records)

            # Load local CSV (if exists)
            if self.local_csv_path.exists():
                logger.info("\n[2] Loading existing local CSV...")
                local_header, local_records, local_notice_ids = self.load_csv_records(self.local_csv_path)
                stats['local_total'] = len(local_records)
            else:
                logger.info("\n[2] No existing local CSV - will create new file")
                local_header = down_header
                local_records = []
                local_notice_ids = set()
                stats['local_total'] = 0

            # Find new records (not in local CSV)
            logger.info("\n[3] Identifying new records...")
            new_records = []

            for record in down_records:
                notice_id = record.get('NoticeId') or record.get('Notice ID')

                if notice_id and notice_id not in local_notice_ids:
                    new_records.append(record)
                    stats['new_records'] += 1
                else:
                    stats['duplicates_skipped'] += 1

            logger.info(f"  New records found: {stats['new_records']:,}")
            logger.info(f"  Duplicates skipped: {stats['duplicates_skipped']:,}")

            # Create backup of local file if it exists
            if self.local_csv_path.exists() and stats['new_records'] > 0:
                logger.info("\n[4] Creating backup of local CSV...")
                backup_file = self.backup_dir / f"ContractOpportunities_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                shutil.copy2(self.local_csv_path, backup_file)
                logger.info(f"  ✓ Backup created: {backup_file}")

            # Merge and write to local file
            if stats['new_records'] > 0:
                logger.info("\n[5] Writing merged CSV...")

                # Combine records
                merged_records = local_records + new_records
                stats['final_total'] = len(merged_records)

                # Write to local file
                with open(self.local_csv_path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.DictWriter(f, fieldnames=down_header)
                    writer.writeheader()
                    writer.writerows(merged_records)

                logger.info(f"  ✓ Merged CSV written: {self.local_csv_path}")
                logger.info(f"  Final record count: {stats['final_total']:,}")

            else:
                logger.info("\n[5] No new records to add - local CSV is up to date")
                stats['final_total'] = stats['local_total']

            return stats

        except Exception as e:
            logger.error(f"✗ Merge failed: {e}")
            raise

    def cleanup_temp_files(self):
        """
        Clean up temporary download files.
        """
        logger.info("\nCleaning up temporary files...")

        try:
            for file in self.temp_dir.glob("sam_download_*.csv"):
                file.unlink()
                logger.info(f"  Deleted: {file}")
        except Exception as e:
            logger.warning(f"  Cleanup warning: {e}")

    def run(self):
        """
        Execute the complete update process.

        Returns:
            bool: True if successful, False otherwise
        """
        start_time = datetime.now()

        logger.info("\n" + "=" * 80)
        logger.info("SAM.GOV CSV UPDATE STARTED")
        logger.info("=" * 80)
        logger.info(f"Start time: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")

        try:
            # Step 1: Download latest CSV
            downloaded_file = self.download_latest_csv()

            if not downloaded_file:
                logger.error("✗ Update failed: Could not download CSV")
                return False

            # Step 2: Merge with local file
            stats = self.merge_csv_files(downloaded_file)

            # Step 3: Cleanup
            self.cleanup_temp_files()

            # Summary
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            logger.info("\n" + "=" * 80)
            logger.info("UPDATE COMPLETE")
            logger.info("=" * 80)
            logger.info(f"Duration: {duration:.1f} seconds")
            logger.info(f"\nStatistics:")
            logger.info(f"  Downloaded records: {stats['downloaded_total']:,}")
            logger.info(f"  Existing local records: {stats['local_total']:,}")
            logger.info(f"  New records added: {stats['new_records']:,}")
            logger.info(f"  Duplicates skipped: {stats['duplicates_skipped']:,}")
            logger.info(f"  Final total: {stats['final_total']:,}")

            if stats['new_records'] > 0:
                logger.info(f"\n✓ SUCCESS: Added {stats['new_records']:,} new opportunities!")
            else:
                logger.info(f"\n✓ SUCCESS: CSV is up to date (no new records)")

            logger.info("=" * 80)

            return True

        except Exception as e:
            logger.error(f"\n✗ Update failed with error: {e}")
            logger.exception("Full traceback:")
            return False


def main():
    """
    Main entry point for standalone execution.
    """
    print("=" * 80)
    print("SAM.gov Contract Opportunities CSV Updater")
    print("=" * 80)

    # Change to project root directory
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    os.chdir(project_root)

    print(f"Working directory: {os.getcwd()}")
    print()

    # Create updater and run
    updater = SAMCSVUpdater()
    success = updater.run()

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
