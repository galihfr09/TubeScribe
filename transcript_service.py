import logging
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled, 
    NoTranscriptFound, 
    VideoUnavailable,
    RequestBlocked,
    IpBlocked
)

class TranscriptService:
    """Service class for handling YouTube transcript operations"""
    
    def __init__(self):
        self.api = YouTubeTranscriptApi()
        self.logger = logging.getLogger(__name__)
    
    def get_transcript(self, video_id, languages=['en'], preserve_formatting=False):
        """
        Get transcript for a YouTube video
        
        Args:
            video_id (str): YouTube video ID
            languages (list): List of language codes in order of preference
            preserve_formatting (bool): Whether to preserve HTML formatting
            
        Returns:
            dict: Transcript data with metadata
        """
        try:
            self.logger.info(f"Fetching transcript for video: {video_id}")
            
            # Fetch transcript
            fetched_transcript = self.api.fetch(
                video_id=video_id,
                languages=languages,
                preserve_formatting=preserve_formatting
            )
            
            # Convert to raw data format
            transcript = fetched_transcript.to_raw_data()
            
            # Calculate total duration
            total_duration = 0
            if transcript:
                last_entry = transcript[-1]
                total_duration = last_entry.get('start', 0) + last_entry.get('duration', 0)
            
            # Build response with metadata from FetchedTranscript object
            response = {
                'status': 'success',
                'video_id': video_id,
                'transcript': transcript,
                'metadata': {
                    'total_entries': len(transcript),
                    'total_duration': round(total_duration, 2),
                    'languages_requested': languages,
                    'preserve_formatting': preserve_formatting,
                    'language': fetched_transcript.language,
                    'language_code': fetched_transcript.language_code,
                    'is_generated': fetched_transcript.is_generated
                }
            }
            
            return response
            
        except TranscriptsDisabled:
            return {
                'status': 'error',
                'error': 'Transcripts are disabled for this video',
                'error_type': 'transcripts_disabled',
                'video_id': video_id
            }
            
        except NoTranscriptFound:
            return {
                'status': 'error',
                'error': f'No transcript found for the requested languages: {", ".join(languages)}',
                'error_type': 'no_transcript_found',
                'video_id': video_id,
                'languages_requested': languages
            }
            
        except VideoUnavailable:
            return {
                'status': 'error',
                'error': 'Video is unavailable or private',
                'error_type': 'video_unavailable',
                'video_id': video_id
            }
            
        except RequestBlocked:
            return {
                'status': 'error',
                'error': 'Request blocked by YouTube. This may be due to rate limiting or IP restrictions.',
                'error_type': 'request_blocked',
                'video_id': video_id
            }
            
        except IpBlocked:
            return {
                'status': 'error',
                'error': 'IP address blocked by YouTube. Please try again later or use a proxy.',
                'error_type': 'ip_blocked',
                'video_id': video_id
            }
            
        except Exception as e:
            self.logger.error(f"Unexpected error fetching transcript: {str(e)}")
            return {
                'status': 'error',
                'error': f'Failed to fetch transcript: {str(e)}',
                'error_type': 'unknown_error',
                'video_id': video_id
            }
    
    def list_transcripts(self, video_id):
        """
        List available transcripts for a video
        
        Args:
            video_id (str): YouTube video ID
            
        Returns:
            dict: Available transcript information
        """
        try:
            self.logger.info(f"Listing transcripts for video: {video_id}")
            
            transcript_list = self.api.list(video_id)
            
            transcripts = []
            for transcript in transcript_list:
                transcript_info = {
                    'language': transcript.language,
                    'language_code': transcript.language_code,
                    'is_generated': transcript.is_generated,
                    'is_translatable': transcript.is_translatable
                }
                
                # Add translation languages if available
                if transcript.is_translatable:
                    transcript_info['translation_languages'] = [
                        {
                            'language': lang.language,
                            'language_code': lang.language_code
                        }
                        for lang in transcript.translation_languages
                    ]
                
                transcripts.append(transcript_info)
            
            return {
                'status': 'success',
                'video_id': video_id,
                'available_transcripts': transcripts,
                'total_count': len(transcripts)
            }
            
        except TranscriptsDisabled:
            return {
                'status': 'error',
                'error': 'Transcripts are disabled for this video',
                'error_type': 'transcripts_disabled',
                'video_id': video_id
            }
            
        except VideoUnavailable:
            return {
                'status': 'error',
                'error': 'Video is unavailable or private',
                'error_type': 'video_unavailable',
                'video_id': video_id
            }
            
        except Exception as e:
            self.logger.error(f"Error listing transcripts: {str(e)}")
            return {
                'status': 'error',
                'error': f'Failed to list transcripts: {str(e)}',
                'error_type': 'unknown_error',
                'video_id': video_id
            }
    
    def get_full_transcript(self, video_id, languages=['en'], separator=' ', include_timestamps=False, escape_special_chars=False):
        """
        Get the full transcript as a single text string
        
        Args:
            video_id (str): YouTube video ID
            languages (list): List of language codes in order of preference
            separator (str): Separator between transcript segments
            include_timestamps (bool): Whether to include timestamps in the output
            escape_special_chars (bool): Whether to escape special characters like \n, \r, \t
            
        Returns:
            dict: Full transcript text with metadata
        """
        try:
            self.logger.info(f"Fetching full transcript for video: {video_id}")
            
            # Fetch transcript using existing method
            transcript_result = self.get_transcript(
                video_id=video_id,
                languages=languages,
                preserve_formatting=False
            )
            
            # Check if there was an error
            if transcript_result.get('status') == 'error':
                return transcript_result
            
            # Extract transcript data
            transcript = transcript_result['transcript']
            
            # Build full transcript text
            if include_timestamps:
                transcript_parts = []
                for entry in transcript:
                    timestamp = self._format_timestamp(entry['start'])
                    text = entry['text'].strip()
                    if text:  # Skip empty text entries
                        if escape_special_chars:
                            text = self._escape_special_characters(text)
                        transcript_parts.append(f"[{timestamp}] {text}")
                full_transcript = separator.join(transcript_parts)
            else:
                # Just concatenate the text
                transcript_parts = []
                for entry in transcript:
                    text = entry['text'].strip()
                    if text:  # Skip empty text entries
                        if escape_special_chars:
                            text = self._escape_special_characters(text)
                        transcript_parts.append(text)
                full_transcript = separator.join(transcript_parts)
            
            # Build response
            response = {
                'status': 'success',
                'video_id': video_id,
                'full_transcript': full_transcript,
                'metadata': transcript_result['metadata'].copy()
            }
            
            # Add full transcript specific metadata
            response['metadata'].update({
                'character_count': len(full_transcript),
                'word_count': len(full_transcript.split()) if full_transcript else 0,
                'separator': separator,
                'include_timestamps': include_timestamps,
                'escape_special_chars': escape_special_chars
            })
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error getting full transcript: {str(e)}")
            return {
                'status': 'error',
                'error': f'Failed to get full transcript: {str(e)}',
                'error_type': 'unknown_error',
                'video_id': video_id
            }
    
    def _format_timestamp(self, seconds):
        """
        Format seconds to MM:SS format
        
        Args:
            seconds (float): Time in seconds
            
        Returns:
            str: Formatted timestamp
        """
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    def _escape_special_characters(self, text):
        """
        Escape special characters in text
        
        Args:
            text (str): Original text
            
        Returns:
            str: Text with escaped special characters
        """
        # Dictionary of escape sequences
        escape_map = {
            '\n': '\\n',
            '\r': '\\r',
            '\t': '\\t',
            '\b': '\\b',
            '\f': '\\f',
            '\v': '\\v',
            '\0': '\\0',
            '\\': '\\\\',
            '"': '\\"',
            "'": "\\'"
        }
        
        # Apply escaping
        for original, escaped in escape_map.items():
            text = text.replace(original, escaped)
            
        return text
