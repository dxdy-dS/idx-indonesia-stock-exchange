#!/usr/bin/env python3
"""
Upload Fetched Data to Git Repository

This script helps users prepare and upload fetched API data to Git.
It creates the proper directory structure and metadata files.

Usage:
    python upload_data.py --endpoint "GetHistoricalPrices" --source-file data.json
    python upload_data.py --endpoint "GetHistoricalPrices" --generate-template
    python upload_data.py --list-existing

Options:
    --endpoint: Name of the API endpoint (e.g., GetHistoricalPrices)
    --source-file: Path to the fetched data file
    --generate-template: Create template files only
    --list-existing: List existing sample data directories
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def create_directory_structure(endpoint_name: str) -> str:
    """Create the directory structure for data upload."""
    # Convert endpoint name to directory name
    dir_name = endpoint_name.replace('/', '_').replace(' ', '_').lower()
    samples_dir = Path(__file__).parent.parent / "samples" / dir_name
    
    # Create directories
    samples_dir.mkdir(parents=True, exist_ok=True)
    
    return str(samples_dir)


def create_metadata_file(endpoint_name: str, endpoint_path: str, samples_dir: str):
    """Create metadata.json file."""
    metadata = {
        "endpoint_name": endpoint_name,
        "endpoint_path": endpoint_path,
        "date_fetched": datetime.now().strftime("%Y-%m-%d"),
        "fetched_by": "",
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "notes": "Add any notes about this endpoint here"
    }
    
    metadata_path = Path(samples_dir) / "metadata.json"
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    return metadata_path


def create_readme(endpoint_name: str, samples_dir: str):
    """Create README.md file."""
    readme_content = f"""# {endpoint_name} - Sample Data

## Overview
This directory contains sample data from the `{endpoint_name}` API endpoint.

## Files

- `metadata.json` - Information about when and how the data was fetched
- `sample_data.json` - Sample API response (first N records)
- `README.md` - This file

## Endpoint Details

**URL:** `/primary/.../{endpoint_name}`

**Method:** GET

**Parameters:**
<!-- Add parameters here -->

## Notes
<!-- Add any observations or notes about this endpoint -->

## Data Source
- Fetched on: {datetime.now().strftime("%Y-%m-%d")}
- Source: IDX (Indonesia Stock Exchange) API
"""
    
    readme_path = Path(samples_dir) / "README.md"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    return readme_path


def copy_sample_data(source_file: str, samples_dir: str, max_records: int = 10):
    """Copy sample data from source file."""
    source_path = Path(source_file)
    if not source_path.exists():
        print(f"Error: Source file not found: {source_file}")
        return None
    
    # Try to read and limit records
    try:
        with open(source_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Limit records if it's a list or has a data field
        if isinstance(data, list) and len(data) > max_records:
            data = data[:max_records]
            print(f"Limited to first {max_records} records")
        elif isinstance(data, dict):
            for key in ['data', 'results', 'items', 'Results']:
                if key in data and isinstance(data[key], list) and len(data[key]) > max_records:
                    data[key] = data[key][:max_records]
                    print(f"Limited to first {max_records} records from '{key}'")
                    break
        
        # Save sample data
        sample_path = Path(samples_dir) / "sample_data.json"
        with open(sample_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return sample_path
    
    except json.JSONDecodeError:
        # If not JSON, copy as-is
        sample_path = Path(samples_dir) / "sample_data.json"
        with open(source_file, 'r', encoding='utf-8') as src:
            with open(sample_path, 'w', encoding='utf-8') as dst:
                dst.write(src.read())
        return sample_path
    
    except Exception as e:
        print(f"Error copying data: {e}")
        return None


def create_git_commands(samples_dir: str, endpoint_name: str):
    """Create git commands file."""
    dir_name = Path(samples_dir).name
    commands = f"""# Git Commands for Upload

# 1. Create new branch
git checkout -b data/{dir_name}

# 2. Add files
git add samples/{dir_name}/

# 3. Commit
git commit -m "data: add samples for {endpoint_name} API endpoint

- Add metadata.json with endpoint info
- Add sample_data.json with API response sample
- Add README.md with documentation

Fetched on: {datetime.now().strftime("%Y-%m-%d")}"

# 4. Push to your fork
git push origin data/{dir_name}

# 5. Create Pull Request on GitHub
# Go to: https://github.com/YOUR_USERNAME/idx-indonesia-stock-exchange/pulls

# Optional: Update schema.md with API documentation
# Edit: references/schema.md
"""
    
    commands_path = Path(samples_dir) / "GIT_COMMANDS.txt"
    with open(commands_path, 'w', encoding='utf-8') as f:
        f.write(commands)
    
    return commands_path


def list_existing_samples():
    """List existing sample directories."""
    samples_dir = Path(__file__).parent.parent / "samples"
    
    if not samples_dir.exists():
        print("No samples directory found yet.")
        return
    
    print("\nExisting Sample Data Directories:")
    print("=" * 50)
    
    dirs = [d for d in samples_dir.iterdir() if d.is_dir()]
    if not dirs:
        print("No sample data directories found.")
        return
    
    for i, dir_path in enumerate(sorted(dirs), 1):
        # Try to read metadata
        metadata_file = dir_path / "metadata.json"
        if metadata_file.exists():
            try:
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                endpoint = metadata.get('endpoint_name', 'Unknown')
                date = metadata.get('date_fetched', 'Unknown')
                print(f"{i}. {dir_path.name}/")
                print(f"   Endpoint: {endpoint}")
                print(f"   Fetched: {date}")
            except:
                print(f"{i}. {dir_path.name}/")
        else:
            print(f"{i}. {dir_path.name}/")
    print()


def generate_template(endpoint_name: str, endpoint_path: str = ""):
    """Generate template files for manual data upload."""
    print(f"\nGenerating template for: {endpoint_name}")
    
    samples_dir = create_directory_structure(endpoint_name)
    print(f"Created directory: {samples_dir}")
    
    # Create metadata
    metadata_path = create_metadata_file(endpoint_name, endpoint_path, samples_dir)
    print(f"Created: {metadata_path}")
    
    # Create README
    readme_path = create_readme(endpoint_name, samples_dir)
    print(f"Created: {readme_path}")
    
    # Create empty sample_data.json template
    template_data = {
        "note": "Paste your API response data here",
        "endpoint": endpoint_name,
        "endpoint_path": endpoint_path,
        "sample_response": {}
    }
    sample_path = Path(samples_dir) / "sample_data.json"
    with open(sample_path, 'w', encoding='utf-8') as f:
        json.dump(template_data, f, indent=2, ensure_ascii=False)
    print(f"Created: {sample_path}")
    
    # Create git commands
    commands_path = create_git_commands(samples_dir, endpoint_name)
    print(f"Created: {commands_path}")
    
    print("\n" + "=" * 50)
    print("Template created successfully!")
    print("\nNext steps:")
    print("1. Edit metadata.json and fill in your details")
    print("2. Replace sample_data.json with actual API response")
    print("3. Update README.md with endpoint documentation")
    print("4. Follow GIT_COMMANDS.txt to upload to GitHub")
    print("=" * 50)


def main():
    parser = argparse.ArgumentParser(
        description="Upload fetched API data to Git repository",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate template for new endpoint
  python upload_data.py --endpoint "GetHistoricalPrices" --generate-template
  
  # Upload existing data file
  python upload_data.py --endpoint "GetHistoricalPrices" --source-file data.json
  
  # List existing sample directories
  python upload_data.py --list-existing
        """
    )
    
    parser.add_argument(
        "--endpoint",
        help="Name of the API endpoint (e.g., GetHistoricalPrices)"
    )
    
    parser.add_argument(
        "--endpoint-path",
        default="",
        help="Full API path (e.g., /primary/MarketData/GetHistoricalPrices)"
    )
    
    parser.add_argument(
        "--source-file",
        help="Path to the fetched data file (JSON format)"
    )
    
    parser.add_argument(
        "--generate-template",
        action="store_true",
        help="Create template files only"
    )
    
    parser.add_argument(
        "--list-existing",
        action="store_true",
        help="List existing sample data directories"
    )
    
    parser.add_argument(
        "--max-records",
        type=int,
        default=10,
        help="Maximum number of records to include (default: 10)"
    )
    
    args = parser.parse_args()
    
    if args.list_existing:
        list_existing_samples()
        return
    
    if not args.endpoint:
        parser.error("--endpoint is required (unless using --list-existing)")
    
    if args.generate_template:
        generate_template(args.endpoint, args.endpoint_path)
        return
    
    if args.source_file:
        # Full upload process
        print(f"\nProcessing upload for: {args.endpoint}")
        print("=" * 50)
        
        # Create directory structure
        samples_dir = create_directory_structure(args.endpoint)
        print(f"Directory: {samples_dir}")
        
        # Create metadata
        metadata_path = create_metadata_file(args.endpoint, args.endpoint_path, samples_dir)
        print(f"Created: metadata.json")
        
        # Create README
        readme_path = create_readme(args.endpoint, samples_dir)
        print(f"Created: README.md")
        
        # Copy sample data
        sample_path = copy_sample_data(args.source_file, samples_dir, args.max_records)
        if sample_path:
            print(f"Created: sample_data.json")
        
        # Create git commands
        commands_path = create_git_commands(samples_dir, args.endpoint)
        print(f"Created: GIT_COMMANDS.txt")
        
        print("\n" + "=" * 50)
        print("Files prepared successfully!")
        print("\nNext steps:")
        print("1. Review and edit the generated files")
        print("2. Run the git commands from GIT_COMMANDS.txt")
        print("3. Create a Pull Request on GitHub")
        print("=" * 50)
    else:
        # No source file, just create template
        print(f"\nNo source file provided. Generating template for: {args.endpoint}")
        generate_template(args.endpoint, args.endpoint_path)


if __name__ == "__main__":
    main()
