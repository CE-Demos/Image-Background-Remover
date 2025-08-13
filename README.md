# Monochrome Background Changer

A simple web application built with Streamlit and Python to automatically change the background of multiple images to a solid monochrome color. The processed images are then uploaded to a Google Cloud Storage (GCS) bucket.

## Features
-   Upload multiple images (`.png`, `.jpg`).
-   Use an interactive color picker to choose the new background color.
-   AI-powered background removal using `rembg`.
-   Automatically uploads processed images to a configured GCS bucket.
-   Ready for deployment on Google Cloud Run.

## Project Structure
```
background-changer-app/
├── app.py
├── config.py
├── requirements.txt
├── Dockerfile
└── README.md
```

## Setup and Local Run

1.  **Clone the repository** (or create the files as described).
2.  **Create a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Authenticate with Google Cloud:**
    *Make sure you have the gcloud CLI installed.*
    ```bash
    gcloud auth application-default login
    ```
5.  **Configure the App:**
    * Open the `config.py` file.
    * Replace `"your-gcs-bucket-name-here"` with the name of your GCS bucket.
6.  **Run the Streamlit app:**
    ```bash
    streamlit run app.py
    ```
    Your app should now be running locally in your web browser.

## Deployment to Google Cloud Run

1.  **Enable APIs:** In your Google Cloud project, make sure the following APIs are enabled:
    * Cloud Run API
    * Artifact Registry API
    * Cloud Build API

2.  **Set up Permissions:** For Cloud Run to access GCS, it's best to use a dedicated service account.
    * Create a service account in the "IAM & Admin" section of the Google Cloud Console.
    * Grant this service account the **"Storage Admin"** role (or at least "Storage Object Creator" and "Storage Object Viewer") on your project or specific GCS bucket.
    * **➡️ Important IAM Permission Note:** For the `blob.make_public()` command to work, the service account running the script needs the `storage.objects.setIamPolicy` permission. The easiest way to grant this is by assigning the **`Storage Object Admin`** (`roles/storage.objectAdmin`) role to your new service account.


3.  **Build the Docker Container:**
    * From your project's root directory in your terminal, run the following command. Replace `PROJECT_ID` with your Google Cloud Project ID.
    ```bash
    gcloud builds submit --tag gcr.io/PROJECT_ID/background-changer
    ```
    This command uses Cloud Build to create your Docker container image and store it in the Artifact Registry.

4.  **Deploy to Cloud Run:**
    * Run the following command to deploy your container.
    ```bash
    gcloud run deploy background-changer \
        --image gcr.io/PROJECT_ID/background-changer \
        --platform managed \
        --region us-central1 \
        --allow-unauthenticated \
        --service-account YOUR_SERVICE_ACCOUNT_EMAIL
    ```
    * **Replace `PROJECT_ID`** with your project ID.
    * **Replace `YOUR_SERVICE_ACCOUNT_EMAIL`** with the email of the service account you created in step 2.
    * You can choose a different `--region` if you prefer.
    * The `--allow-unauthenticated` flag makes your app public.

5.  **Access Your App:** Cloud Run will provide you with a URL to access your deployed application.