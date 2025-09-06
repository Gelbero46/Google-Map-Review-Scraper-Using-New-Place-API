# Google Places API Reviews Scraper

A Python tool to extract Google Reviews and business information using the official Google Places API (New). Gets comprehensive review data including author details, ratings, timestamps, and localized text.

## Features

- 📊 Extract business details (name, rating, address, contact info)
- 📝 Get detailed reviews with author attribution
- 🌍 Multi-language support with original + translated text
- 📅 Precise timestamps and relative dates
- 💾 Export to CSV and JSON formats
- ⚡ Uses official Google Places API (New) for reliability

## Sample Output

```json
{
  "business_info": {
    "name": "Black Tree Realty Group",
    "rating": 4.8,
    "user_rating_count": 124,
    "formatted_address": "123 Main St, City, State"
  },
  "reviews": [
    {
      "author": {
        "name": "John Smith",
        "uri": "https://www.google.com/maps/contrib/...",
        "photo_uri": "https://lh3.googleusercontent.com/..."
      },
      "rating": 5,
      "text": "Excellent service and professional team...",
      "publish_date": "2024-01-15",
      "language_code": "en"
    }
  ]
}
```

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/google-places-reviews-scraper.git
   cd google-places-reviews-scraper
   ```

2. **Install dependencies**
   ```bash
   uv pip sync requirements.txt
   ```

3. **Set up your API key** (see [API Setup](#api-setup) below)

## API Setup

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"New Project"** or select existing project
3. Enter project name and click **"Create"**

### Step 2: Enable Places API

1. In your project dashboard, go to **"APIs & Services" → "Library"**
2. Search for **"Places API (New)"**
3. Click on it and press **"Enable"**

### Step 3: Create API Key

1. Go to **"APIs & Services" → "Credentials"**
2. Click **"+ CREATE CREDENTIALS" → "API key"**
3. Copy your API key (keep it secure!)
4. *Optional*: Click **"Restrict key"** to limit to Places API only

### Step 4: Set up Billing

⚠️ **Billing account required** (even for free tier)

1. Go to **"Billing"** in Cloud Console
2. Link a billing account to your project
3. **Don't worry**: You get free quota each month before charges

### Step 5: Configure Environment

Create a `.env` file in your project directory:

```env
GOOGLE_PLACES_API_KEY=your_api_key_here
```

## Usage

### Basic Usage

```python
from google_places_scraper import GooglePlacesNewAPIScraper

# Initialize scraper
scraper = GooglePlacesNewAPIScraper(api_key="your_api_key")

# Get reviews for a place
result = scraper.scrape_reviews(place_id="ChIJ32JSLO9MXWIR6GgwbZOAevE")

print(f"Found {len(result['reviews'])} reviews")
```

### Command Line

```bash
python google_places_scraper.py
```

Update the `PLACE_ID` variable in the script to scrape different businesses.

### Finding Place IDs
**Method 1: Place ID Finder for Google Chrome Extension**
[Use Google's Place ID Finder Search to find Place IDs by business name.](https://chromewebstore.google.com/detail/place-id-finder-for-googl/gdnnaahojechcmemagbbbbnoiieolafp)

**Method 2: Google Maps URL**
1. Go to Google Maps
2. Search for a business
3. Look at the URL: `https://www.google.com/maps/place/Business+Name/data=...!3m1!4b1!4m6!3m5!1s[PLACE_ID]`

**Method 3: Browser Console**
1. Open business on Google Maps
2. Open browser DevTools → Console
3. Run: `APP_OPTIONS.find(o => o[1]?.includes?.('place/')).slice(-1)[0]`

## Output Files

The script generates two files in the `output/` directory:

- **CSV file**: Flattened review data for spreadsheet analysis
- **JSON file**: Complete data including business info and nested review details

## Configuration

Edit these variables in `main()`:

```python
PLACE_ID = "your_place_id_here"        # Target business
LANGUAGE_CODE = 'en'                   # Review language
API_KEY = os.getenv('GOOGLE_PLACES_API_KEY')
```

## API Limits & Pricing

### Free Tier
- $200 credit per month for new users
- Includes thousands of free requests

### Pricing (after free tier)
- **Basic Data**: ~$0.017 per request
- **Contact/Atmosphere Data**: ~$0.027 per request
- Reviews fall under "Atmosphere" category

### Rate Limits
- No specific rate limits mentioned in documentation
- Reasonable usage recommended

### Review Limitations
- ⚠️ **~5 reviews maximum** per place (Google's policy)
- Reviews are sorted by relevance
- No pagination available for reviews

## Troubleshooting

### Common Issues

**"API key not found"**
- Check your `.env` file exists and has correct variable name
- Ensure no spaces around the `=` sign

**"API not enabled"**
- Make sure you enabled **Places API (New)**, not the legacy version
- Wait a few minutes after enabling

**"Billing required"**
- Places API requires billing even for free tier usage
- Add a payment method in Google Cloud Console

**"No reviews found"**
- Some businesses have reviews but API returns limited data
- Try different Place IDs to test your setup

### Getting Help

1. Check [Google Places API documentation](https://developers.google.com/maps/documentation/places/web-service/place-details)
2. Verify your API key has proper permissions
3. Test with a known business that has reviews

## License

MIT License - feel free to use and modify for your projects.

## Contributing

Pull requests welcome! Please ensure your code follows the existing style and includes appropriate error handling.