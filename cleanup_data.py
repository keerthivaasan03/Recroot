import os
from app import app, db
from models import User, Candidate, Recruiter, Job, Application
import shutil

def cleanup():
    with app.app_context():
        print("Starting cleanup process...")
        
        # 1. Clear Database Tables
        print("Clearing database tables...")
        try:
            # Delete in order to handle foreign key constraints
            num_apps = Application.query.delete()
            num_jobs = Job.query.delete()
            num_candidates = Candidate.query.delete()
            num_recruiters = Recruiter.query.delete()
            num_users = User.query.delete()
            
            db.session.commit()
            print(f"Deleted: {num_apps} applications, {num_jobs} jobs, {num_candidates} candidates, {num_recruiters} recruiters, {num_users} users.")
        except Exception as e:
            db.session.rollback()
            print(f"Error clearing database: {e}")
            return

        # 2. Clear Uploads Folder
        print("Clearing uploads folder...")
        upload_folder = app.config['UPLOAD_FOLDER']
        if os.path.exists(upload_folder):
            for filename in os.listdir(upload_folder):
                file_path = os.path.join(upload_folder, filename)
                try:
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                        print(f"Deleted file: {filename}")
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                        print(f"Deleted directory: {filename}")
                except Exception as e:
                    print(f"Failed to delete {file_path}. Reason: {e}")
        else:
            print(f"Upload folder {upload_folder} does not exist.")

        print("Cleanup complete.")

if __name__ == "__main__":
    cleanup()
