# SpideR - Local Search Engine

A powerful local document search engine built with Python and Flask. SpideR allows you to quickly search through multiple document types (.txt, .pdf, .docx, etc.) with an intuitive web interface.

## Features

- **Fast Full-Text Search**: Leverages inverted indexing for lightning-fast document searches
- **Multi-Format Support**: Search through .txt, .pdf, .docx, and other document formats
- **Multi-Word Queries**: Search for multiple keywords with AND logic (all keywords must be present)
- **Fuzzy Matching**: Uses Levenshtein distance for approximate string matching
- **Search Result Highlighting**: Query terms are highlighted in yellow within search results
- **Document Snippets**: Preview matching content from documents
- **Quick File Access**: Open files or file locations directly from search results
- **Web Interface**: Clean, responsive Flask-based UI for easy searching
- **Result Caching**: Caches search results for improved performance on repeated queries

## Project Structure

```
├── app.py                      # Flask application and routes
├── search_engine.py            # Core search functionality
├── indexer.py                  # Document indexing logic
├── crawl.py                    # Web crawling functionality
├── multi_word_search.py        # Multi-keyword search handler
├── one_word_search.py          # Single keyword search handler
├── spotlight.py                # Spotlight-like search features
├── launcher.py                 # Application launcher
├── SR_launcher.py              # Alternative launcher
├── index.json                  # Pre-built inverted index
├── filename_index.json         # Filename index mapping
├── folders.json                # Folder structure index
├── documents/                  # Sample documents for searching
│   ├── dbms.txt
│   ├── ml.txt
│   └── python.txt
├── templates/
│   └── index.html              # Web interface HTML
└── static/
    └── style.css               # UI styling
```

## Installation

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Setup

1. **Clone or download the project**
   ```bash
   cd "d:\Projects\Search Engine\local search"
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**
   - **Windows (PowerShell)**:
     ```bash
     Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
     .\.venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD)**:
     ```bash
     .venv\Scripts\activate.bat
     ```
   - **macOS/Linux**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install flask Levenshtein pypdf python-docx
   ```

## Usage

### Web Interface

1. **Start the Flask application**:
   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

3. **Search for documents**:
   - Type your search query in the search box
   - Click "CRAWL" to search
   - Results will display with highlighted matching terms and file paths
   - Click file names to open documents or use the location button to open in file explorer

### Command-Line Search

For quick searches from the terminal:

**Multi-word search**:
```bash
python multi_word_search.py
```
Enter your search query when prompted.

**Single-word search**:
```bash
python one_word_search.py
```

## How It Works

### Indexing Process
1. **Document Extraction**: The indexer scans the `documents/` folder and extracts text from various file formats
2. **Index Building**: Creates an inverted index mapping each word to the documents containing it
3. **Index Storage**: Saves the index to `index.json` for fast retrieval

### Search Process
1. **Query Parsing**: User query is split into individual keywords
2. **Index Lookup**: Each keyword is looked up in the inverted index
3. **Result Intersection**: For multi-word queries, only documents containing ALL keywords are returned
4. **Result Formatting**: Results are enhanced with:
   - Document snippets showing context
   - Highlighted query terms
   - File paths for quick access
5. **Caching**: Results are cached to speed up repeated searches

### Fuzzy Matching
Uses Levenshtein distance algorithm to find similar terms and handle typos or variations in spelling.

## API Routes

### Flask Routes

- **GET/POST `/`** - Main search interface
  - **POST Parameters**: 
    - `query` (string): Search query
  - **Returns**: Rendered HTML with search results

- **GET `/open`** - Open a file
  - **Query Parameters**:
    - `path` (string): Full file path to open
  - **Returns**: HTTP 204 No Content

- **GET `/open_location`** - Open file in Explorer/Finder
  - **Query Parameters**:
    - `path` (string): File path to highlight in file manager
  - **Returns**: HTTP 204 No Content

## Configuration

### Document Folder
To search different documents, update the `DOCUMENT_FOLDER` variable in:
- `search_engine.py`
- `indexer.py`
- Other search modules

Default location: `documents/`

### Index Files
- `index.json` - Inverted word index
- `filename_index.json` - Filename mapping
- `folders.json` - Directory structure

Regenerate indexes by running the indexer after adding new documents.

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Flask | Latest | Web framework |
| Levenshtein | Latest | Fuzzy string matching |
| pypdf | Latest | PDF text extraction |
| python-docx | Latest | DOCX document handling |

## Example Searches

- **"python machine learning"** - Documents containing both "python" AND "machine learning"
- **"database"** - Documents containing the word "database"
- **"algoritm"** - May find "algorithm" via fuzzy matching

## Performance Tips

1. **Rebuild Index Regularly**: After adding new documents, regenerate indexes for best performance
2. **Cache Management**: The search cache improves performance on repeated queries
3. **Document Size**: Extremely large documents may take longer to process

## Troubleshooting

### Search returns no results
- Verify documents are in the `documents/` folder
- Check that index files (`index.json`) are properly generated
- Ensure keywords are spelled correctly

### Flask server won't start
- Verify port 5000 is not in use
- Check that all dependencies are installed
- Review Python version compatibility (3.7+)

### PDF/DOCX files not opening
- Verify file paths are correct
- Check file permissions
- Ensure required libraries (pypdf, python-docx) are installed

## Future Enhancements

- Advanced search filters (date range, file type)
- Search history
- Bookmark/save frequently used searches
- Batch indexing for large document collections
- Support for additional file formats (xlsx, pptx, etc.)
- Full-text search with phrase queries
- Search analytics and statistics

## License

This project is open source and available for personal and educational use.

## Contributing

Feel free to fork this project and submit pull requests for improvements!

## Support

For issues or questions, please create an issue in the project repository.

---

**Created with ❤️ for efficient local document searching**
