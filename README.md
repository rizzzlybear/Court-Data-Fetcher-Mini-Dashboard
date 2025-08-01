# Indian Court Case Tracker

A web application for fetching and displaying case metadata and orders from Indian courts.

## Chosen Court
**Delhi High Court** (https://delhihighcourt.nic.in/)

This application targets the Delhi High Court website to fetch case information, parties, dates, and order/judgment PDFs.

## Features

- **Case Search**: Search by Case Type, Case Number, and Filing Year
- **Metadata Display**: Shows parties' names, filing dates, next hearing dates
- **PDF Downloads**: Access to order/judgment PDFs
- **Query Logging**: All searches and responses logged to SQLite database
- **Error Handling**: User-friendly error messages for invalid cases or site issues

## Technical Approach

### CAPTCHA/Bypass Strategy
- Uses Playwright with stealth mode to mimic real browser behavior
- Implements random delays and user-agent rotation
- Handles session management to maintain cookies
- Uses headless browser with realistic viewport and navigation patterns

### Tech Stack
- **Backend**: Python Flask
- **Web Scraping**: Playwright (headless browser automation)
- **Database**: SQLite for logging and caching
- **Frontend**: HTML, CSS, JavaScript
- **PDF Handling**: Direct download and storage

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js (for Playwright browsers)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd indian-court-tracker
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers**
   ```bash
   playwright install
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database**
   ```bash
   python init_db.py
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   Open http://localhost:5000 in your browser

## Environment Variables

Create a `.env` file with the following variables:

```env
FLASK_ENV=development
FLASK_DEBUG=1
DATABASE_URL=sqlite:///court_tracker.db
PLAYWRIGHT_HEADLESS=true
DELAY_MIN=1
DELAY_MAX=3
MAX_RETRIES=3
```

## Project Structure

```
indian-court-tracker/
├── app.py                 # Main Flask application
├── scraper.py            # Web scraping logic with Playwright
├── models.py             # Database models
├── init_db.py           # Database initialization
├── requirements.txt      # Python dependencies
├── static/              # Static files (CSS, JS)
├── templates/           # HTML templates
├── downloads/           # Downloaded PDFs
├── logs/               # Application logs
└── README.md           # This file
```

## API Endpoints

- `GET /` - Main search form
- `POST /search` - Submit case search
- `GET /case/<case_id>` - View case details
- `GET /download/<filename>` - Download PDF file

## Database Schema

### queries table
- id (Primary Key)
- case_type, case_number, filing_year
- search_timestamp
- response_data (JSON)
- status (success/error)

### cases table
- id (Primary Key)
- case_number, case_type, filing_year
- petitioner, respondent
- filing_date, next_hearing_date
- orders (JSON array)

## Error Handling

The application handles various error scenarios:
- Invalid case numbers
- Network timeouts
- Site maintenance/downtime
- CAPTCHA challenges
- Missing case data

## License

MIT License - see LICENSE file for details.

## Demo

A 5-minute demo video showing the end-to-end flow is available in the `demo/` directory.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Troubleshooting

### Common Issues

1. **Playwright browser not found**
   ```bash
   playwright install
   ```

2. **Database errors**
   ```bash
   python init_db.py
   ```

3. **Scraping blocked**
   - Check if the court website is accessible
   - Verify network connectivity
   - Try increasing delays in .env file

### Logs

Check the `logs/` directory for detailed error logs and debugging information. 