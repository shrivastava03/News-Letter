# Weekly Tech Newsletter Generator

The **Weekly Tech Newsletter Generator** is a standalone Python project that automatically fetches and filters technology-related articles from multiple RSS feeds. It then compiles them into a clean, well-formatted HTML newsletter and optionally emails it to your inbox. The system focuses exclusively on tech news using keyword-based filtering.

## Features

- Automatically fetches tech articles from popular sources such as **TechCrunch**, **Hacker News**, **The Verge**, **Wired**, and more.  
- Filters out non-tech topics (like politics, sports, entertainment, etc.) using an intelligent keyword-matching system.  
- Generates a beautiful and responsive HTML newsletter grouped by source.  
- Optionally sends the newsletter via **email** using SMTP.  
- Fully standalone — requires no external web app or server.  

## Requirements

- Python 3.8 or higher  
- Internet connection for fetching feeds  
- Optional email configuration (for sending newsletters automatically)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/Weekly-Tech-Newsletter-Generator.git
   cd Weekly-Tech-Newsletter-Generator
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the project root and add your environment variables:
   ```env
   FROM_EMAIL=youremail@example.com
   EMAIL_PASSWORD=yourpassword
   TO_EMAIL=recipient@example.com
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SEND_EMAIL=false
   ```

   - Set `SEND_EMAIL=true` only if you want the script to email the newsletter automatically.
   - The email settings are optional, you can still generate newsletters without sending emails.

## Usage

To generate your weekly tech newsletter, simply run:
```bash
python newsletter_generator.py
```

What happens:
1. The script fetches articles from the last 7 days across all configured tech feeds.  
2. It filters them for tech relevance using keyword logic.  
3. Generates a formatted HTML file in the `newsletters/` folder.  
4. (Optional) Sends the newsletter via email if configured in the `.env` file.  

You can open the HTML file in your browser to view the curated newsletter.

## Folder Structure

```bash
.
├── newsletter_generator.py
├── requirements.txt
├── .env
└── newsletters/
    └── newsletter_YYYYMMDD.html
```

## Example Output

After running the script, check the `newsletters/` directory.  
You’ll find a file like:

```bash
newsletters/newsletter_20251111.html
```

Open it in your browser to see a fully formatted tech newsletter grouped by source.

## Environment Variables (Optional)

| Variable | Description |
|-----------|--------------|
| FROM_EMAIL | Sender email address |
| EMAIL_PASSWORD | Password or app-specific password |
| TO_EMAIL | Recipient email address |
| SMTP_SERVER | SMTP server (default: smtp.gmail.com) |
| SMTP_PORT | SMTP port (default: 587) |
| SEND_EMAIL | Set to `true` to enable email sending |

## License

This project is open-source and free to use under the **MIT License**.
