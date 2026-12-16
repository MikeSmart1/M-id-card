# Smart School ID Generator

A Flask web application inspired by the supplied reference screenshot. It includes a student information form, photo upload, live ID preview, QR-code generation, and PNG download.

## Requirements
- Python 3.10 or newer
- pip

## Run on Windows
1. Extract this project ZIP.
2. Open the extracted `smart_school_id_generator` folder in VS Code.
3. Open Terminal in VS Code.
4. Create a virtual environment:

   ```bash
   py -m venv venv
   venv\Scripts\activate
   ```

5. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

6. Start the application:

   ```bash
   python app.py
   ```

7. Open `http://127.0.0.1:5000` in your browser.

## Run on Ubuntu / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000`.

## Notes
- The sample student values are editable demonstration data.
- Upload PNG, JPG, JPEG, or WEBP photographs (maximum 8 MB).
- Generated ID cards are saved in `static/generated/`.
- This is a learning/demo project. Before real school deployment, add authentication, database storage, access controls, backups, and a school-approved privacy policy.
-