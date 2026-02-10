#!/usr/bin/env python3
"""
Transcript Summarizer using Ollama
Reads transcript files and generates summaries using a local LLM
"""

import os
import sys
import json
import requests
from pathlib import Path


def get_ollama_response(prompt, model="llama3.2"):
    """Send a prompt to Ollama and get the response."""
    url = "http://localhost:11434/api/generate"
    
    data = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    
    try:
        response = requests.post(url, json=data)
        response.raise_for_status()
        result = response.json()
        return result.get('response', '')
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to Ollama. Make sure it's running with 'ollama serve'")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def read_transcript(filepath):
    """Read transcript file content."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading file {filepath}: {e}")
        return None


def save_summary(summary, original_filepath):
    """Save summary to a file."""
    # Create summaries directory
    summaries_dir = os.path.join(os.path.dirname(original_filepath), 'summaries')
    os.makedirs(summaries_dir, exist_ok=True)
    
    # Generate summary filename
    original_name = os.path.basename(original_filepath)
    summary_name = original_name.replace('.txt', '_summary.txt')
    summary_path = os.path.join(summaries_dir, summary_name)
    
    try:
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary)
        return summary_path
    except Exception as e:
        print(f"Error saving summary: {e}")
        return None


def summarize_transcript(transcript_path, model="llama3.2"):
    """Summarize a single transcript."""
    print(f"\nProcessing: {os.path.basename(transcript_path)}")
    
    # Read transcript
    content = read_transcript(transcript_path)
    if not content:
        return False
    
    print(f"Transcript length: {len(content)} characters")
    
    # Create summary prompt
    prompt = f"""Please provide a comprehensive summary of the following video transcript. Include:
1. Main topic and key points
2. Important details or insights
3. Any conclusions or takeaways

Transcript:
{content}

Summary:"""
    
    print("Generating summary...")
    
    # Get summary from Ollama
    summary = get_ollama_response(prompt, model)
    
    if not summary:
        return False
    
    # Save summary
    summary_path = save_summary(summary, transcript_path)
    
    if summary_path:
        print(f"✓ Summary saved to: {summary_path}")
        print("\n" + "=" * 70)
        print("SUMMARY:")
        print("=" * 70)
        print(summary)
        print("=" * 70 + "\n")
        return True
    else:
        return False


def main():
    """Main function."""
    print("Transcript Summarizer using Ollama")
    print("=" * 70)
    
    # Get transcripts directory
    transcripts_dir = os.path.expanduser("~/youtube_transcript_scraper/transcripts")
    
    if not os.path.exists(transcripts_dir):
        print(f"Error: Transcripts directory not found: {transcripts_dir}")
        sys.exit(1)
    
    # Get all transcript files
    transcript_files = [f for f in os.listdir(transcripts_dir) 
                       if f.endswith('.txt') and os.path.isfile(os.path.join(transcripts_dir, f))]
    
    if not transcript_files:
        print(f"No transcript files found in {transcripts_dir}")
        sys.exit(1)
    
    print(f"\nFound {len(transcript_files)} transcript(s)")
    
    # Check if auto-summarize mode (called from transcript scraper)
    auto_file = os.environ.get('AUTO_SUMMARIZE_FILE')
    
    # Get available Ollama models
    try:
        result = os.popen('ollama list').read()
        print("\nAvailable Ollama models:")
        print(result)
    except:
        pass
    
    # Ask which model to use (no default)
    model = input("Enter model name: ").strip()
    
    if not model:
        print("Error: No model specified")
        sys.exit(1)
    
    print(f"\nUsing model: {model}")
    
    # If auto-summarize mode, process only the specified file
    if auto_file and os.path.exists(auto_file):
        transcript_files = [os.path.basename(auto_file)]
        print(f"\nAuto-summarizing: {os.path.basename(auto_file)}")
    # Ask whether to summarize all or select one
    elif len(transcript_files) > 1:
        print("\nOptions:")
        print("1. Summarize all transcripts")
        print("2. Select a specific transcript")
        
        option = input("\nChoose option (1 or 2): ").strip()
        
        if option == "2":
            print("\nAvailable transcripts:")
            for i, filename in enumerate(transcript_files, 1):
                print(f"{i}. {filename}")
            
            selection = input("\nEnter number: ").strip()
            try:
                index = int(selection) - 1
                if 0 <= index < len(transcript_files):
                    transcript_files = [transcript_files[index]]
                else:
                    print("Invalid selection")
                    sys.exit(1)
            except ValueError:
                print("Invalid input")
                sys.exit(1)
    
    # Process transcripts
    success_count = 0
    for filename in transcript_files:
        filepath = os.path.join(transcripts_dir, filename)
        if summarize_transcript(filepath, model):
            success_count += 1
    
    print(f"\n{'=' * 70}")
    print(f"✓ Successfully summarized {success_count}/{len(transcript_files)} transcript(s)")
    print(f"Summaries saved to: {os.path.join(transcripts_dir, 'summaries')}")


if __name__ == "__main__":
    main()