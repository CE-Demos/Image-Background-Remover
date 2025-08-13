# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt ./

# Install any needed packages specified in requirements.txt
# --no-cache-dir reduces image size
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your app's code into the container
COPY . .

# Set the command to run your app using streamlit
# It listens on port 8080, which is standard for Cloud Run
CMD ["streamlit", "run", "app.py", "--server.port=8080", "--server.headless=true"]