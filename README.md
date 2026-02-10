# YouTube Transcript Scraper & Summarizer

A Python-based tool to download YouTube video transcripts and automatically summarize them using local LLMs via Ollama.

## Features

- 📥 Download transcripts from YouTube videos
- 🤖 Summarize transcripts using local LLMs (Ollama)
- 📁 Organized file structure with automatic directory management
- 🔄 Seamless workflow - download and summarize in one go
- 🎯 Support for multiple Ollama models
- 📝 Clean, readable filenames based on video titles

## Prerequisites

- Python 3.6 or higher
- [Ollama](https://ollama.ai/) installed and running
- An Ollama model downloaded (e.g., `ollama pull llama3.2`)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/youtube-transcript-summarizer.git
cd youtube-transcript-summarizer
```

2. Install required Python packages:
```bash
pip install yt-dlp requests
```

3. Make sure Ollama is running:
```bash
ollama serve
```

## Usage

### Method 1: Download and Summarize (Recommended)

Run the transcript scraper, which will offer to summarize after downloading:

```bash
python3 youtube_transcript_scraper_ytdlp.py
```

1. Enter a YouTube URL when prompted
2. Wait for the transcript to download
3. When asked "Would you like to summarize this transcript now?", type `y`
4. Select your Ollama model
5. View the summary immediately

### Method 2: Download Only

To just download transcripts without summarizing:

```bash
python3 youtube_transcript_scraper_ytdlp.py
```

Type `n` when asked about summarization.

### Method 3: Summarize Existing Transcripts

To summarize previously downloaded transcripts:

```bash
python3 summarize_transcripts.py
```

You can choose to:
- Summarize all transcripts at once
- Select a specific transcript to summarize

## File Structure

```
youtube-transcript-summarizer/
├── youtube_transcript_scraper_ytdlp.py  # Main scraper script
├── summarize_transcripts.py              # Summarizer script
├── transcripts/                          # Downloaded transcripts
│   ├── Video_Title_1.txt
│   ├── Video_Title_2.txt
│   └── summaries/                        # Generated summaries
│       ├── Video_Title_1_summary.txt
│       └── Video_Title_2_summary.txt
├── README.md
└── requirements.txt
```

## How It Works

1. **Transcript Scraper** (`youtube_transcript_scraper_ytdlp.py`):
   - Uses yt-dlp to fetch video metadata and transcripts
   - Prefers manual subtitles over auto-generated ones
   - Saves transcripts to `~/youtube_transcript_scraper/transcripts/`
   - Generates clean filenames based on video titles

2. **Summarizer** (`summarize_transcripts.py`):
   - Uses Ollama API to generate summaries
   - Supports any Ollama model you have installed
   - Displays summaries in terminal and saves them to files
   - Organizes summaries in a separate `summaries/` subfolder

## Configuration

The scripts automatically create the following directory structure:
```
~/youtube_transcript_scraper/
├── transcripts/
│   └── summaries/
```

You can modify the output directory by editing the `output_dir` variable in the scripts.

## Supported Models

The summarizer works with any Ollama model. Popular choices include:
- `llama3.2` - Fast and efficient
- `mistral` - Good balance of speed and quality
- `deepseek-v3.1` - High quality summaries
- `codellama` - Good for technical content

Check available models:
```bash
ollama list
```

## Troubleshooting

### "Could not connect to Ollama"
- Make sure Ollama is running: `ollama serve`
- Check if the model exists: `ollama list`

### "No transcript found"
- Some videos have transcripts/captions disabled
- Try a different video
- Check if the video is available in your region

### "yt-dlp is not installed"
```bash
pip install yt-dlp
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - feel free to use this project however you'd like!

## Acknowledgments

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for video transcript extraction
- [Ollama](https://ollama.ai/) for local LLM inference
