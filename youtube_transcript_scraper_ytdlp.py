#!/usr/bin/env python3
"""
YouTube Transcript Scraper using yt-dlp
More reliable alternative to youtube-transcript-api
"""

import sys
import re
import json
import os

try:
    import yt_dlp
except ImportError:
    print("Error: yt-dlp is not installed")
    print("Install it with: pip install yt-dlp")
    sys.exit(1)


def extract_video_id(url):
    """Extract video ID from YouTube URL."""
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)',
        r'youtube\.com\/embed\/([^&\n?#]+)',
        r'youtube\.com\/v\/([^&\n?#]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    # If no pattern matches, assume it's already a video ID
    return url


def get_transcript(video_url):
    """Fetch transcript using yt-dlp."""
    try:
        ydl_opts = {
            'skip_download': True,
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': ['en'],
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print("Downloading video information...")
            info = ydl.extract_info(video_url, download=False)
            
            # Get video title
            title = info.get('title', 'Unknown')
            channel = info.get('uploader', 'Unknown')
            
            print(f"Title: {title}")
            print(f"Channel: {channel}")
            print()
            
            # Try to get subtitles
            subtitles = info.get('subtitles', {})
            automatic_captions = info.get('automatic_captions', {})
            
            transcript_text = None
            transcript_type = None
            
            # Prefer manual subtitles over auto-generated
            if 'en' in subtitles:
                print("Found manual English subtitles")
                transcript_data = subtitles['en']
                transcript_type = "manual"
            elif 'en' in automatic_captions:
                print("Found auto-generated English captions")
                transcript_data = automatic_captions['en']
                transcript_type = "auto"
            else:
                print("No English subtitles found")
                # Try first available language
                all_subs = {**subtitles, **automatic_captions}
                if all_subs:
                    first_lang = list(all_subs.keys())[0]
                    print(f"Using subtitles in: {first_lang}")
                    transcript_data = all_subs[first_lang]
                    transcript_type = "other"
                else:
                    return None, None, None
            
            # Find JSON3 format (most reliable)
            json_subtitle = None
            for sub in transcript_data:
                if sub.get('ext') == 'json3':
                    json_subtitle = sub
                    break
            
            # If no json3, try srv3 or any available format
            if not json_subtitle:
                json_subtitle = transcript_data[0] if transcript_data else None
            
            if json_subtitle:
                # Download the subtitle file
                subtitle_url = json_subtitle.get('url')
                if subtitle_url:
                    import urllib.request
                    with urllib.request.urlopen(subtitle_url) as response:
                        subtitle_content = response.read().decode('utf-8')
                        
                        # Parse JSON subtitle format
                        if json_subtitle.get('ext') == 'json3':
                            transcript_text = parse_json3_subtitles(subtitle_content)
                        else:
                            # Try to parse as JSON anyway
                            try:
                                transcript_text = parse_json3_subtitles(subtitle_content)
                            except:
                                # Fallback: just return raw content
                                transcript_text = subtitle_content
            
            return transcript_text, title, channel
            
    except Exception as e:
        print(f"Error: {e}")
        return None, None, None


def parse_json3_subtitles(json_content):
    """Parse JSON3 subtitle format."""
    try:
        data = json.loads(json_content)
        
        text_parts = []
        
        # JSON3 format has events with segments
        if 'events' in data:
            for event in data['events']:
                if 'segs' in event:
                    for seg in event['segs']:
                        if 'utf8' in seg:
                            text_parts.append(seg['utf8'])
        
        return ' '.join(text_parts).strip()
    except:
        # If parsing fails, return raw content
        return json_content


def save_to_file(content, filename):
    """Save content to a text file."""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"\n✓ Transcript saved to: {filename}")
        return True
    except Exception as e:
        print(f"✗ Error saving file: {e}")
        return False


def main():
    """Main function to run the transcript scraper."""
    print("YouTube Transcript Scraper (using yt-dlp)")
    print("=" * 70)
    
    # Always prompt for video URL
    video_url = input("\nEnter YouTube URL or video ID: ").strip()
    
    if not video_url:
        print("Error: No URL provided")
        sys.exit(1)
    
    # If it's just a video ID, construct full URL
    if not video_url.startswith('http'):
        video_id = video_url
        video_url = f"https://www.youtube.com/watch?v={video_id}"
    else:
        video_id = extract_video_id(video_url)
    
    print(f"\nVideo ID: {video_id}")
    print()
    
    # Get transcript
    transcript, title, channel = get_transcript(video_url)
    
    if transcript is None:
        print("\n✗ Failed to fetch transcript")
        print("\nPossible reasons:")
        print("  - Transcripts/captions are disabled for this video")
        print("  - The video is private or unavailable")
        print("  - No captions exist for this video")
        sys.exit(1)
    
    # Generate filename using title or video ID
    if title and title != 'Unknown':
        # Sanitize title for filename
        safe_title = re.sub(r'[<>:"/\\|?*]', '', title)  # Remove invalid chars
        safe_title = re.sub(r'\s+', '_', safe_title)  # Replace spaces with underscores
        safe_title = re.sub(r'_+', '_', safe_title)  # Remove multiple underscores
        safe_title = safe_title.strip('_')  # Remove leading/trailing underscores
        safe_title = safe_title[:80]  # Limit length
        output_filename = f"{safe_title}.txt"
    else:
        output_filename = f"{video_id}.txt"
    
    # Set output directory to ~/youtube_transcript_scraper/transcripts
    output_dir = os.path.expanduser("~/youtube_transcript_scraper/transcripts")
    
    # Create directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Full path for output file
    output_path = os.path.join(output_dir, output_filename)
    
    # Save to file
    if save_to_file(transcript, output_path):
        print(f"Total characters: {len(transcript)}")
        print(f"Total words: {len(transcript.split())}")
        print("\n✓ Done!")
        
        # Ask if user wants to summarize
        print("\n" + "=" * 70)
        summarize = input("Would you like to summarize this transcript now? (y/n): ").strip().lower()
        
        if summarize == 'y':
            # Import and run summarization
            import subprocess
            script_dir = os.path.dirname(os.path.abspath(__file__))
            summarizer_path = os.path.join(script_dir, 'summarize_transcripts.py')
            
            if os.path.exists(summarizer_path):
                print("\nLaunching summarizer...\n")
                # Set environment variable to auto-select this file
                env = os.environ.copy()
                env['AUTO_SUMMARIZE_FILE'] = output_path
                subprocess.run(['python3', summarizer_path], env=env)
            else:
                print(f"Error: summarize_transcripts.py not found in {script_dir}")
                print("Please make sure both scripts are in the same directory.")
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()