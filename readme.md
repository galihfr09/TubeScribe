# YouTube Transcript API

## Overview

YouTube Transcript API is a Flask-based web service that provides RESTful endpoints for extracting transcripts and subtitles from YouTube videos. The service offers both a programmatic API and a user-friendly web interface for testing and documentation. It supports multiple languages, automatic translations, and detailed metadata extraction, built on top of the youtube-transcript-api Python library.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask web framework serving as the primary application server
- **Service Layer**: Modular `TranscriptService` class that encapsulates YouTube transcript operations and error handling
- **API Design**: RESTful endpoints supporting both GET and POST methods for flexibility in client integration
- **API Endpoints**: 
  - `/api/transcript` - Get structured transcript with timestamps
  - `/api/transcript/full` - Get complete transcript as plain text with optional timestamps
  - `/api/transcript/list/{video_id}` - List available transcripts for a video
- **Error Handling**: Comprehensive exception handling for YouTube API-specific errors (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable, RequestBlocked, IpBlocked)

### Frontend Architecture
- **Template Engine**: Jinja2 templating with a base template system for consistent UI structure
- **UI Framework**: Bootstrap 5 for responsive design and component styling
- **JavaScript**: Vanilla JavaScript for API interaction and dynamic content updates
- **Styling**: Custom CSS with YouTube-inspired color scheme and modern design patterns

### Input Processing
- **URL Parsing**: Flexible input handling that accepts both YouTube video IDs and full URLs
- **Language Support**: Multi-language transcript fetching with fallback mechanisms
- **Parameter Handling**: Support for optional formatting preservation and language preferences

### Response Structure
- **JSON API**: Standardized JSON responses with consistent error and success formats
- **Metadata Inclusion**: Rich transcript data including timing information, duration, and language metadata
- **Error Responses**: Detailed error messages with appropriate HTTP status codes

## External Dependencies

### Core Libraries
- **Flask**: Web framework for HTTP request handling and routing
- **youtube-transcript-api**: Primary library for YouTube transcript extraction and API interaction
- **urllib**: Built-in Python library for URL parsing and query parameter extraction

### Frontend Dependencies
- **Bootstrap 5**: CSS framework loaded via CDN for responsive UI components
- **Google Fonts**: Roboto and Inter font families for modern typography
- **Feather Icons**: Icon library for consistent UI iconography

### YouTube API Integration
- **youtube-transcript-api**: Handles all YouTube-specific operations including transcript fetching, language detection, and error handling
- **Automatic Language Detection**: Supports multiple language codes with preference ordering
- **Translation Support**: Built-in capability for transcript translation when available
