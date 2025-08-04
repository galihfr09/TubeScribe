import os
import logging
from flask import Flask, render_template, request, jsonify
from transcript_service import TranscriptService
from urllib.parse import urlparse, parse_qs

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Create the Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

# Initialize transcript service
transcript_service = TranscriptService()

@app.route('/')
def index():
    """Main page with API documentation and testing interface"""
    return render_template('index.html')

@app.route('/api/transcript', methods=['GET', 'POST'])
def get_transcript():
    """
    Extract transcript from YouTube video
    
    Query Parameters (GET) or JSON Body (POST):
    - video_id or url: YouTube video ID or full URL
    - languages: Optional comma-separated list of language codes (default: en)
    - preserve_formatting: Optional boolean to preserve HTML formatting
    
    Returns:
    JSON response with transcript data or error message
    """
    try:
        # Handle both GET and POST requests
        if request.method == 'POST':
            data = request.get_json() or {}
        else:
            data = request.args.to_dict()
        
        # Extract video identifier
        video_input = data.get('video_id') or data.get('url')
        if not video_input:
            return jsonify({
                'error': 'Missing required parameter: video_id or url',
                'status': 'error'
            }), 400
        
        # Extract video ID from URL if needed
        video_id = extract_video_id(video_input)
        if not video_id:
            return jsonify({
                'error': 'Invalid YouTube URL or video ID',
                'status': 'error'
            }), 400
        
        # Parse language preferences
        languages = data.get('languages', 'en')
        if isinstance(languages, str):
            languages = [lang.strip() for lang in languages.split(',')]
        
        # Parse formatting preference
        preserve_formatting = data.get('preserve_formatting', 'false').lower() == 'true'
        
        # Get transcript
        result = transcript_service.get_transcript(
            video_id=video_id,
            languages=languages,
            preserve_formatting=preserve_formatting
        )
        
        return jsonify(result)
        
    except Exception as e:
        app.logger.error(f"Error processing transcript request: {str(e)}")
        return jsonify({
            'error': f'Internal server error: {str(e)}',
            'status': 'error'
        }), 500

@app.route('/api/transcript/full', methods=['GET', 'POST'])
def get_full_transcript():
    """
    Get full transcript as plain text
    
    Query Parameters (GET) or JSON Body (POST):
    - video_id or url: YouTube video ID or full URL
    - languages: Optional comma-separated list of language codes (default: en)
    - separator: Optional separator between transcript segments (default: space)
    - include_timestamps: Optional boolean to include timestamps (default: false)
    - escape_special_chars: Optional boolean to remove special characters (default: false)
    
    Returns:
    Plain text transcript or JSON with error
    """
    try:
        # Handle both GET and POST requests
        if request.method == 'POST':
            data = request.get_json() or {}
        else:
            data = request.args.to_dict()
        
        # Extract video identifier
        video_input = data.get('video_id') or data.get('url')
        if not video_input:
            return jsonify({
                'error': 'Missing required parameter: video_id or url',
                'status': 'error'
            }), 400
        
        # Extract video ID from URL if needed
        video_id = extract_video_id(video_input)
        if not video_id:
            return jsonify({
                'error': 'Invalid YouTube URL or video ID',
                'status': 'error'
            }), 400
        
        # Parse parameters
        languages = data.get('languages', 'en')
        if isinstance(languages, str):
            languages = [lang.strip() for lang in languages.split(',')]
        
        separator = data.get('separator', ' ')
        include_timestamps_raw = data.get('include_timestamps', 'false')
        if isinstance(include_timestamps_raw, bool):
            include_timestamps = include_timestamps_raw
        else:
            include_timestamps = str(include_timestamps_raw).lower() == 'true'
            
        escape_special_chars_raw = data.get('escape_special_chars', 'false')
        if isinstance(escape_special_chars_raw, bool):
            escape_special_chars = escape_special_chars_raw
        else:
            escape_special_chars = str(escape_special_chars_raw).lower() == 'true'
        
        # Get transcript
        result = transcript_service.get_full_transcript(
            video_id=video_id,
            languages=languages,
            separator=separator,
            include_timestamps=include_timestamps,
            escape_special_chars=escape_special_chars
        )
        
        if result.get('status') == 'error':
            return jsonify(result), 400
        
        # Return as plain text or JSON based on request
        if request.headers.get('Accept') == 'text/plain':
            return result['full_transcript'], 200, {'Content-Type': 'text/plain; charset=utf-8'}
        else:
            return jsonify(result)
        
    except Exception as e:
        app.logger.error(f"Error processing full transcript request: {str(e)}")
        return jsonify({
            'error': f'Internal server error: {str(e)}',
            'status': 'error'
        }), 500

@app.route('/api/transcript/list/<video_id>')
def list_transcripts(video_id):
    """
    List available transcripts for a YouTube video
    
    Path Parameters:
    - video_id: YouTube video ID
    
    Returns:
    JSON response with available transcript information
    """
    try:
        result = transcript_service.list_transcripts(video_id)
        return jsonify(result)
        
    except Exception as e:
        app.logger.error(f"Error listing transcripts: {str(e)}")
        return jsonify({
            'error': f'Failed to list transcripts: {str(e)}',
            'status': 'error'
        }), 500

def extract_video_id(video_input):
    """
    Extract YouTube video ID from URL or return video ID if already provided
    
    Args:
        video_input: YouTube URL or video ID
        
    Returns:
        str: Video ID or None if invalid
    """
    # If it's already a video ID (11 characters, alphanumeric and some symbols)
    if len(video_input) == 11 and not video_input.startswith('http'):
        return video_input
    
    # Parse URL to extract video ID
    try:
        parsed_url = urlparse(video_input)
        
        # Handle youtube.com URLs
        if 'youtube.com' in parsed_url.netloc:
            if '/watch' in parsed_url.path:
                query_params = parse_qs(parsed_url.query)
                return query_params.get('v', [None])[0]
            elif '/embed/' in parsed_url.path:
                return parsed_url.path.split('/embed/')[-1].split('?')[0]
        
        # Handle youtu.be URLs
        elif 'youtu.be' in parsed_url.netloc:
            return parsed_url.path.lstrip('/')
            
    except Exception as e:
        app.logger.error(f"Error parsing video URL: {str(e)}")
    
    return None

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Endpoint not found',
        'status': 'error'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'error': 'Internal server error',
        'status': 'error'
    }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
