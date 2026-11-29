#!/usr/bin/env python3
"""
temp_cleanup.py - Cyber301 Automation Project

Based on the "Organizing Files" and "Scheduling Tasks" chapters of
Automate the Boring Stuff with Python (Al Sweigart). The book shows how to
walk a folder tree with os.walk(), delete files safely, and launch a script
on a schedule. This script combines those ideas into a weekly clean-up of
temporary files.

It deletes files in the temp folder that are older than a set number of days
(7 by default), removes folders that end up empty, skips anything that is in
use, and writes what it did to a log file.
"""

import argparse
import datetime
import os
import tempfile
import time

# Log file is saved next to this script so it is easy to find.
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cleanup_log.txt')


def log(message):
    """Print a message and add it to the log file with a timestamp."""
    stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    line = f'[{stamp}] {message}'
    print(line)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def format_size(num_bytes):
    """Turn a number of bytes into something readable like 12.4 MB."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if num_bytes < 1024:
            return f'{num_bytes:.1f} {unit}'
        num_bytes /= 1024
    return f'{num_bytes:.1f} TB'


def clean_folder(folder, days, dry_run):
    """Delete files older than `days` inside `folder` and its subfolders."""
    cutoff = time.time() - days * 24 * 60 * 60   # anything modified before this is old
    deleted_count = 0
    skipped_count = 0
    freed_bytes = 0

    # os.walk goes through every folder; topdown=False visits the deepest
    # folders first, so empty folders can be removed after their files are gone.
    for current_folder, subfolders, files in os.walk(folder, topdown=False):

        # --- Delete old files ---
        for filename in files:
            path = os.path.join(current_folder, filename)
            try:
                if os.path.getmtime(path) < cutoff:
                    size = os.path.getsize(path)
                    if not dry_run:
                        os.unlink(path)
                    deleted_count += 1
                    freed_bytes += size
            except (PermissionError, OSError):
                # File is in use or protected, so leave it alone.
                skipped_count += 1

        # --- Remove folders that are now empty ---
        if current_folder != folder:
            try:
                if not os.listdir(current_folder) and not dry_run:
                    os.rmdir(current_folder)
            except (PermissionError, OSError):
                pass

    return deleted_count, skipped_count, freed_bytes


def main():
    parser = argparse.ArgumentParser(description='Delete old temporary files.')
    parser.add_argument('--folder', default=tempfile.gettempdir(),
                        help='folder to clean (default: the system temp folder)')
    parser.add_argument('--days', type=int, default=7,
                        help='delete files older than this many days (default: 7)')
    parser.add_argument('--dry-run', action='store_true',
                        help='only show what would be deleted')
    args = parser.parse_args()

    if not os.path.isdir(args.folder):
        log(f'Folder not found: {args.folder}')
        return

    mode = 'DRY RUN' if args.dry_run else 'CLEANUP'
    log(f'{mode} started on {args.folder} (files older than {args.days} days)')

    deleted, skipped, freed = clean_folder(args.folder, args.days, args.dry_run)

    verb = 'Would delete' if args.dry_run else 'Deleted'
    log(f'{verb} {deleted} files, freeing {format_size(freed)}. '
        f'Skipped {skipped} files that were in use.')


if __name__ == '__main__':
    main()