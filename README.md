# Transcribe

A simple application designed to transcribe video or audio files into text. This project was a quick solution created to help someone with a specific need.

### Purpose
The application takes a video or audio file as input and transcribes the content into a text file.

### Features
The app provides three different output formats for the transcribed text:
* Text with timestamps.
* A single block of text.
* Each sentence on a new line.

### Note
During the transcription process, the application will lock up. This was left as a known behavior because the app was designed for a specific, immediate purpose and was not intended for a multithreaded user interface.