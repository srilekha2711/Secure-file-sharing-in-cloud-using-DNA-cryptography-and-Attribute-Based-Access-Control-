import os
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
import io

SCOPES = ['https://www.googleapis.com/auth/drive']

def authenticate():
    creds = None
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    service = build('drive', 'v3', credentials=creds)
    return service

def list_files(service):
    try:
        results = service.files().list(
            pageSize=50,
            fields="files(id, name, properties)"  # Ensure properties included
        ).execute()
        return results.get('files', [])
    except Exception as e:
        print(f"Error listing files: {e}")
        return []

def upload_file(service, user, filename, filepath, properties=None):
    try:
        file_metadata = {
            'name': filename,
            'properties': properties or {}
        }
        media = MediaFileUpload(filepath, resumable=True)
        file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id,name,properties'
        ).execute()
        print(f'File uploaded. ID: {file.get("id")}, Properties: {properties}')
        return file
    except Exception as e:
        print(f"Error uploading file: {e}")
        return None

def download_file(service, user, file_id, dest_path):
    try:
        request = service.files().get_media(fileId=file_id)
        fh = io.FileIO(dest_path, 'wb')
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f"Download progress: {int(status.progress() * 100)}%")
        fh.close()
        print(f"Downloaded to {dest_path}")
    except Exception as e:
        print(f"Error downloading file: {e}")
        raise
