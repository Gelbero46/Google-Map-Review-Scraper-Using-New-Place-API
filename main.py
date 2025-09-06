import requests
import json
import csv
import os
import time
from datetime import datetime
from typing import Dict, List, Optional

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("💡 Install python-dotenv: pip install python-dotenv requests")
    pass

class GooglePlacesNewAPIScraper:
    def __init__(self, api_key: str):
        """Initialize the Google Places API (New) client"""
        self.api_key = api_key
        self.base_url = "https://places.googleapis.com/v1/places"
        self.session = requests.Session()
        
        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'X-Goog-Api-Key': api_key,
            'X-Goog-FieldMask': '*'  # Request all available fields
        })
    
    def get_place_details(self, place_id: str, language_code: str = 'en') -> Dict:
        """
        Get comprehensive place details using the New Places API
        """
        url = f"{self.base_url}/{place_id}"
        
        try:
            print(f"🌐 Requesting place details for: {place_id}")
            
            # Make the API request
            response = self.session.get(url, params={'languageCode': language_code})
            response.raise_for_status()
            
            place_data = response.json()
            print(f"✅ Successfully retrieved place data")
            
            return place_data
            
        except requests.exceptions.HTTPError as e:
            error_detail = ""
            try:
                error_data = response.json()
                error_detail = error_data.get('error', {}).get('message', str(e))
            except:
                error_detail = str(e)
            
            print(f"❌ HTTP Error: {error_detail}")
            return {}
        except requests.exceptions.RequestException as e:
            print(f"❌ Request Error: {e}")
            return {}
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return {}
    
    def format_business_info(self, place_data: Dict) -> Dict:
        """
        Extract and format business information from place data
        """
        business_info = {}
        
        # Basic info
        business_info['place_id'] = place_data.get('id', '')
        business_info['name'] = place_data.get('name', '')
        
        # Display name (with localization)
        display_name = place_data.get('displayName', {})
        if isinstance(display_name, dict):
            business_info['display_name'] = display_name.get('text', business_info['name'])
        else:
            business_info['display_name'] = business_info['name']
        
        # Rating and review count
        business_info['rating'] = place_data.get('rating', 0)
        business_info['user_rating_count'] = place_data.get('userRatingCount', 0)
        
        # Contact information
        business_info['formatted_address'] = place_data.get('formattedAddress', '')
        business_info['phone_national'] = place_data.get('nationalPhoneNumber', '')
        business_info['phone_international'] = place_data.get('internationalPhoneNumber', '')
        business_info['website'] = place_data.get('websiteUri', '')
        business_info['google_maps_uri'] = place_data.get('googleMapsUri', '')
        
        # Business status and type
        business_info['business_status'] = place_data.get('businessStatus', '')
        business_info['primary_type'] = place_data.get('primaryType', '')
        business_info['types'] = place_data.get('types', [])
        
        # Location
        location = place_data.get('location', {})
        if location:
            business_info['latitude'] = location.get('latitude', 0)
            business_info['longitude'] = location.get('longitude', 0)
        
        # Additional business features
        business_info['price_level'] = place_data.get('priceLevel', '')
        business_info['takeout'] = place_data.get('takeout', None)
        business_info['delivery'] = place_data.get('delivery', None)
        business_info['dine_in'] = place_data.get('dineIn', None)
        
        return business_info
    
    def format_reviews(self, reviews_data: List[Dict]) -> List[Dict]:
        """
        Format review data from the New Places API structure
        """
        formatted_reviews = []
        
        for review in reviews_data:
            formatted_review = {}
            
            # Author information
            author_attribution = review.get('authorAttribution', {})
            formatted_review['author'] = {
                'name': author_attribution.get('displayName', 'Anonymous'),
                'uri': author_attribution.get('uri', ''),
                'photo_uri': author_attribution.get('photoUri', '')
            }
            
            # Review content
            formatted_review['rating'] = review.get('rating', 0)
            
            # Review text with localization support
            text_obj = review.get('text', {})
            if isinstance(text_obj, dict):
                formatted_review['text'] = text_obj.get('text', '')
                formatted_review['language_code'] = text_obj.get('languageCode', '')
            else:
                formatted_review['text'] = str(text_obj) if text_obj else ''
                formatted_review['language_code'] = ''
            
            # Original review text (if different from translated)
            original_text = review.get('originalText', {})
            if isinstance(original_text, dict):
                formatted_review['original_text'] = original_text.get('text', '')
                formatted_review['original_language_code'] = original_text.get('languageCode', '')
            else:
                formatted_review['original_text'] = formatted_review['text']
                formatted_review['original_language_code'] = formatted_review['language_code']
            
            # Timestamps
            formatted_review['publish_time'] = review.get('publishTime', '')
            formatted_review['relative_publish_time_description'] = review.get('relativePublishTimeDescription', '')
            
            # Convert publish_time to readable format
            if formatted_review['publish_time']:
                try:
                    # Parse ISO format timestamp
                    dt = datetime.fromisoformat(formatted_review['publish_time'].replace('Z', '+00:00'))
                    formatted_review['publish_date'] = dt.strftime('%Y-%m-%d')
                    formatted_review['publish_datetime'] = dt.strftime('%Y-%m-%d %H:%M:%S UTC')
                except:
                    formatted_review['publish_date'] = formatted_review['publish_time']
                    formatted_review['publish_datetime'] = formatted_review['publish_time']
            else:
                formatted_review['publish_date'] = ''
                formatted_review['publish_datetime'] = ''
            
            formatted_reviews.append(formatted_review)
        
        return formatted_reviews
    
    def scrape_reviews(self, place_id: str, language_code: str = 'en') -> Dict:
        """
        Main method to scrape reviews using Google Places API (New)
        """
        print(f"🚀 Fetching place details and reviews for Place ID: {place_id}")
        
        place_data = self.get_place_details(place_id, language_code)
        
        if not place_data:
            return {
                'business_info': {},
                'reviews': [],
                'total_scraped': 0,
                'error': 'Failed to fetch place data'
            }
        
        # Format business information
        business_info = self.format_business_info(place_data)
        
        # Extract and format reviews
        reviews_data = place_data.get('reviews', [])
        formatted_reviews = self.format_reviews(reviews_data)
        
        print(f"🏢 {business_info['display_name']}")
        print(f"   Rating: {business_info['rating']}⭐ ({business_info['user_rating_count']} total reviews)")
        print(f"   Address: {business_info['formatted_address']}")
        print(f"   Type: {business_info['primary_type']}")
        print(f"✅ Retrieved {len(formatted_reviews)} detailed reviews")
        
        if len(formatted_reviews) > 0:
            print(f"📊 Review summary:")
            ratings_count = {}
            for review in formatted_reviews:
                rating = review['rating']
                ratings_count[rating] = ratings_count.get(rating, 0) + 1
            
            for rating in sorted(ratings_count.keys(), reverse=True):
                print(f"   {rating}⭐: {ratings_count[rating]} reviews")
        
        return {
            'business_info': business_info,
            'reviews': formatted_reviews,
            'total_scraped': len(formatted_reviews),
            'api_note': 'Google Places API (New) - Complete review data with author attribution'
        }

def save_reviews(data: Dict, filename_prefix: str = "reviews") -> Dict[str, str]:
    """
    Save reviews to CSV and JSON files with comprehensive data
    """
    # Create output folder
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save CSV
    csv_file = os.path.join(output_dir, f"{filename_prefix}_{timestamp}.csv")
    
    if data["reviews"]:
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            # Create comprehensive CSV data
            csv_reviews = []
            for review in data["reviews"]:
                csv_row = {
                    'author_name': review.get('author', {}).get('name', 'Anonymous'),
                    'author_uri': review.get('author', {}).get('uri', ''),
                    'rating': review.get('rating', 0),
                    'review_text': review.get('text', ''),
                    'original_text': review.get('original_text', ''),
                    'language_code': review.get('language_code', ''),
                    'original_language_code': review.get('original_language_code', ''),
                    'publish_date': review.get('publish_date', ''),
                    'publish_datetime': review.get('publish_datetime', ''),
                    'relative_time': review.get('relative_publish_time_description', ''),
                    'author_photo': review.get('author', {}).get('photo_uri', '')
                }
                csv_reviews.append(csv_row)
            
            writer = csv.DictWriter(f, fieldnames=csv_reviews[0].keys())
            writer.writeheader()
            writer.writerows(csv_reviews)
        
        print(f"📄 CSV saved: {csv_file}")
    else:
        print("📄 No reviews to save to CSV")
    
    # Save full JSON with all data
    json_file = os.path.join(output_dir, f"{filename_prefix}_{timestamp}.json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"📋 Full JSON saved: {json_file}")
    
    return {"csv": csv_file, "json": json_file}

def main():
    """
    Main function
    """
    # Configuration
    PLACE_ID = "ChIJ32JSLO9MXWIR6GgwbZOAevE"  # Black Tree Realty Group
    API_KEY = os.getenv('GOOGLE_PLACES_API_KEY')
    LANGUAGE_CODE = 'en'  # Request reviews in English
    
    if not API_KEY:
        print("❌ Error: GOOGLE_PLACES_API_KEY environment variable not found")
        print("💡 Setup instructions:")
        print("   1. Go to: https://console.cloud.google.com/apis/credentials")
        print("   2. Create API key and enable Places API (New)")
        print("   3. Add to .env file: GOOGLE_PLACES_API_KEY=your_key_here")
        return -1
    
    print("=" * 70)
    print("🗺️  GOOGLE PLACES API (NEW) REVIEWS SCRAPER")
    print("=" * 70)
    print("✨ Using the latest Google Places API with comprehensive review data")
    print()
    
    # Initialize scraper
    scraper = GooglePlacesNewAPIScraper(API_KEY)
    
    try:
        # Scrape reviews
        result = scraper.scrape_reviews(PLACE_ID, LANGUAGE_CODE)
        
        if result.get("error"):
            print(f"\n❌ {result['error']}")
            return -1
        
        if result["reviews"]:
            print(f"\n🎉 SUCCESS! Retrieved {result['total_scraped']} detailed reviews")
            
            # Save files
            files = save_reviews(result, "black_tree_realty_reviews")
            print(f"\n✅ Files saved:")
            print(f"   📁 CSV: {files['csv']}")
            print(f"   📁 JSON: {files['json']}")
            
            # Display sample review
            if result["reviews"]:
                sample_review = result["reviews"][0]
                print(f"\n📝 Sample review:")
                print(f"   Author: {sample_review['author']['name']}")
                print(f"   Rating: {sample_review['rating']}⭐")
                print(f"   Date: {sample_review['publish_date']}")
                print(f"   Text: {sample_review['text'][:200]}{'...' if len(sample_review['text']) > 200 else ''}")
        else:
            print(f"\n⚠️  No reviews found for this place")
            print(f"   Business: {result['business_info'].get('display_name', 'Unknown')}")
            print(f"   Total reviews on Google: {result['business_info'].get('user_rating_count', 0)}")
    
    except KeyboardInterrupt:
        print("\n⚠️ Stopped by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()