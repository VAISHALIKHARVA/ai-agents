# Data Directory

This directory is used by the AI Agent for safe file operations.

## Purpose

The AI Agent's file operations tool is restricted to this directory for security reasons. All file read/write operations will be performed within this folder.

## Usage

- **Reading files**: The agent can read files from this directory
- **Writing files**: The agent can create and write to files in this directory
- **File types**: Supported formats include .txt, .json, .csv, .md, and .log files
- **Size limit**: Files are limited to 1MB maximum size

## Security

- File operations are restricted to this directory only
- No access to system files or directories outside this folder
- All operations are logged for audit purposes
- Files in this directory are excluded from version control (see .gitignore)

## Examples

The AI Agent can help you with tasks like:
- Saving research findings to text files
- Creating data files in JSON or CSV format
- Writing notes and documentation
- Processing and analyzing data files

## File Management

- Use descriptive filenames for easy identification
- Organize files in subdirectories if needed
- Regular cleanup of temporary files is recommended
- Backup important files outside this directory

## Troubleshooting

If you encounter issues with file operations:
1. Check that the file is in this directory
2. Verify the file extension is supported
3. Ensure the file size is under 1MB
4. Check file permissions

For more information, see the AI Agent documentation.
