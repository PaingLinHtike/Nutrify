# Nutrify

## Project Logo

<p align="center">
  <img src="frontend/logo.png" width="144" alt="Nutrify logo">
</p>

Nutrify helps you log meals from a photo or camera frame. Review the suggested food, enter the portion in grams, and track calories, macronutrients, and water intake over time.

You can [run the prediction API locally](#installation) without an account. To save meals and view your history, [configure Supabase](#environment-configuration-env).

## Technology Badges

![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-FF6F00?logo=tensorflow&logoColor=white)
![Keras](https://img.shields.io/badge/Keras-D00000?logo=keras&logoColor=white)
![ONNX Runtime](https://img.shields.io/badge/ONNX_Runtime-005CED?logo=onnx&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Supabase](https://img.shields.io/badge/Supabase-237A57?logo=supabase&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)

## Clickable Table of Contents

1. [Project Logo](#project-logo)
2. [Technology Badges](#technology-badges)
3. [Clickable Table of Contents](#clickable-table-of-contents)
4. [Real Screenshots](#real-screenshots)
5. [System Architecture](#system-architecture)
6. [Workflow](#workflow)
7. [Dataset Information](#dataset-information)
8. [AI Model Methodology](#ai-model-methodology)
9. [Model Performance](#model-performance)
10. [Installation](#installation)
11. [Environment Configuration (.env)](#environment-configuration-env)
12. [Database Schema](#database-schema)
13. [Testing](#testing)
14. [Limitations](#limitations)
15. [Future Improvements](#future-improvements)
16. [Contributors](#contributors)
17. [Contact Information](#contact-information)

## Real Screenshots

These six screenshots show Nutrify. The [sign-in page](frontend/auth.html) uses the project name, while the [signed-in pages](frontend/index.html) still display **VitaVision** and [FastAPI](main.py) still sets the title to **VitaVision API**.

The images use relative paths under `docs/screenshots/`. GitHub can display them only when the image files and this README are on the same branch.

### 1. Dashboard

![Nutrify dashboard showing daily calorie, macronutrient, and hydration goals](./docs/screenshots/dashboard.jpg)

### 2. Log Meal

![Nutrify Log Meal page with gallery upload and camera controls](./docs/screenshots/log-meal.jpg)

### 3. History

![Nutrify History page with a daily summary and weekly and monthly tabs](./docs/screenshots/history.jpg)

### 4. Statistics

![Nutrify Statistics page with meals by type, water intake, and a seven-day chart](./docs/screenshots/statistics.jpg)

### 5. Profile

![Nutrify Profile page with identifying details masked](./docs/screenshots/profile.jpg)

### 6. Sign In / Sign Up

![Nutrify email and password sign-in form with a Sign Up tab](./docs/screenshots/nutrify-sign-in.png)

## System Architecture

```mermaid
flowchart TD
    UI["Frontend: HTML, CSS and JavaScript"] -->|Photo or camera frame| API["Backend: FastAPI"]
    API --> Gate{"AI model: food score at least 0.5?"}
    Gate -->|No| Reject["Return a non-food result"]
    Gate -->|Yes: upload| Upload["EfficientNetV2B0 via Keras"]
    Gate -->|Yes: camera| Camera["YOLO11s-cls via ONNX Runtime"]
    Upload --> Lookup["Backend: look up nutrition in the CSV"]
    Camera --> Lookup
    Lookup -->|Top three labels and nutrition if available| Review["Frontend: confirm food and portion"]
    Review -->|Save meal and image metadata| DB[("Database: Supabase PostgreSQL")]
    Review -->|Upload photo| Storage["Supabase Storage"]
    UI <-->|Sign up and sign in| Auth["Supabase Auth"]
    UI <-->|Profiles, hydration and history| DB
```

[FastAPI](main.py) serves the pages, static assets, and both prediction routes. It loads the models and nutrition CSV locally. **A prediction alone does not save a meal.** After confirmation, the [browser](frontend/tracker.js) writes to Supabase using the signed-in user's session. The models have no direct database connection.

## Workflow

1. **Sign in or register** with email and password. [Onboarding](frontend/onboarding.js) opens when the profile, height, or weight is missing.
2. **Open Log Meal.** Select a photo from the gallery or grant camera access. The [frontend](frontend/app.js) sends a multipart `file` to `POST /predict` for uploads or `POST /predict-yolo` for camera frames.
3. **Review the result.** The backend checks for food first. If the image passes, it ranks three labels and looks up the top label's nutrition per 100 g.
4. **Confirm or correct the food.** The browser queries `food_nutrition` for corrections or missing values. If no match is available, it reports that nutrition data is unavailable.
5. **Choose a meal type and enter a weight** from 1 to 2,000 g. The browser multiplies each per-100 g value by `serving weight / 100`. A 150 g serving uses 1.5 times the reference values.
6. **Select Save Meal.** The [upload helper](frontend/upload.js) stores the photo and creates a `food_images` row. The browser inserts the meal with the returned image ID. If the upload fails, the meal can still be saved without an image.
7. **Check the dashboard.** Add water, review daily meals in History, and compare trends in Statistics. The [tracker](frontend/tracker.js) updates the user's daily summary.

## Dataset Information

| Dataset | Evidence in this repository | How it is used |
| --- | --- | --- |
| Food vs. non-food | The [binary training notebook](notebooks/train_food_not_food_accuracy_colab.ipynb) references [avnishs17/food_not_food](https://huggingface.co/datasets/avnishs17/food_not_food). It specifies **8,000 expected input rows** and describes 4,000 images per class. | These are pre-filter expectations. The notebook groups duplicates before dividing the data into training, validation, calibration, test, and hard-example mining sets. |
| Food categories | The [collection notebook](notebooks/data_download.ipynb) calls the Pexels API. One saved [split notebook](notebooks/train_test_split.ipynb) run reports **9,009 files**: 7,207 train and 1,802 test. | The [upload notebook](notebooks/00_food_vision_100_food_model_test.ipynb) reads `100_whole_foods/train` and `100_whole_foods/test`. The [YOLO notebook](notebooks/fine_tune_yolo11_food_detection.ipynb) creates its own per-class split, targeting 15% each for validation and testing and using the remainder for training. |
| Nutrition | The [USDA exploration notebook](data_exploration/usda_food_data_exploration.ipynb) accompanies a [CSV with 95 distinct food names](data_exploration/target_hundred_whole_food_nutrition_info.csv). | The backend looks up calories and macronutrients per 100 g. **94 of the 100 labels** resolve after applying the aliases in `main.py`. |
| Demo photos | Seven [sample images](sample_food_images/) are included. | Use them for smoke tests. They include foods outside the supported classes. |

The training archive `100_whole_foods.zip` and final split manifests are absent from this branch. The notebook counts describe preparation steps; they cannot establish the final training set size or the source of every image.

**TODO:** Document the dataset revision, source of each image, and final split counts for each checkpoint. Verify licensing, attribution requirements, and redistribution rights for the training and sample images before sharing them.

## AI Model Methodology

Both recognition routes use the same binary food check, then run one classifier on the whole image. The [Python label list](main.py), [camera class file](model/realtime_food_recognition_100_foods_classes.txt), and [ONNX export](https://huggingface.co/PaingLinHtike/nutrify-models/blob/main/model/realtime_food_recognition_100_foods.onnx) agree on **100 distinct labels in the same order**. Both food classifiers have 100 outputs.

| Stage | Shipped model | Processing in `main.py` |
| --- | --- | --- |
| Food check | [EfficientNetV2S](https://huggingface.co/PaingLinHtike/nutrify-models/blob/main/model/food_or_not_food_detector_v2.keras) | Resize RGB to 224 × 224 and divide pixels by 255. A single sigmoid score below **0.5** stops classification. |
| Gallery upload | [EfficientNetV2B0](https://huggingface.co/PaingLinHtike/nutrify-models/blob/main/model/food-100-version.keras) | Resize RGB to 380 × 380. Pass pixel values to Keras without an extra division by 255. Global average pooling and a 100-unit softmax produce the class scores. |
| Camera frame | [YOLO11s-cls checkpoint](https://huggingface.co/PaingLinHtike/nutrify-models/blob/main/model/realtime_food_recognition_100_foods.pt) exported to ONNX | Resize RGB to 224 × 224, divide by 255, and arrange the input as `[1, 3, 224, 224]`. ONNX Runtime returns scores for the full frame. |

The [upload notebook](notebooks/00_food_vision_100_food_model_test.ipynb) freezes the pretrained backbone and trains a classification head. The camera notebook fine-tunes `yolo11s-cls.pt` using folder labels. Neither route estimates weight or draws bounding boxes. The backend calculates its 0–10 health score from nutrition values using rules in `calculate_health_score()`.

## Model Performance

**YOLO11s-cls validation only.** The [PyTorch checkpoint](https://huggingface.co/PaingLinHtike/nutrify-models/blob/main/model/realtime_food_recognition_100_foods.pt) records these values in `train_metrics` with `split` set to `val`. They match epoch 34 in `train_results`.

| Validation metric | Recorded value |
| --- | ---: |
| Top-1 accuracy (`metrics/accuracy_top1`) | 69.19% |
| Top-5 accuracy (`metrics/accuracy_top5`) | 90.105% |
| Validation loss (`val/loss`) | 1.37083 |

These scores apply only to the PyTorch classifier on its validation split. They do not measure held-out test accuracy, ONNX performance, or end-to-end recognition. The API returns three candidates; top-5 accuracy does not establish top-3 accuracy.

| Missing evidence | What to report |
| --- | --- |
| Keras food/non-food check | **TODO:** Measure precision, recall, and false-positive rate at the deployed threshold of 0.5. The notebook's metrics and threshold JSON files are absent. |
| Keras upload classifier | **TODO:** Measure top-1 and top-3 accuracy on an independent test set. The notebook uses `test_data` for validation during training and has no saved evaluation output. |
| ONNX camera classifier | **TODO:** Evaluate the exported model on labeled images and record latency with the device and preprocessing details. |
| End-to-end recognition | **TODO:** Test both routes with the food check enabled, including non-food inputs. |

## Installation

**Verified locally:** The [uv](https://docs.astral.sh/uv/) command below started Nutrify on Windows with Python 3.11 in an existing `100-food` checkout. Both prediction routes passed the [smoke tests](#testing) without signing in. A fresh clone, Conda installation, and authenticated Supabase workflow have not been tested.

The [environment file](config/environment.yml) specifies Python 3.11. Neither its pip package list nor the `uv` commands pin package versions, so later installations may resolve different versions.

**1. Get the `100-food` branch with Git.** Skip this step if you already have the checkout.

```bash
git clone --branch 100-food https://github.com/PaingLinHtike/Nutrify.git
cd Nutrify
```

**2. Start the server from the repository root.** Choose one option. [main.py](main.py) resolves `frontend/`, `model/`, and `data_exploration/` relative to the working directory.

**Option A — uv (verified locally).** This starts the server in an isolated environment using the downloaded models. It requires no training or separate frontend build.

```bash
uv run --isolated --no-project --python 3.11 --with fastapi --with uvicorn --with onnxruntime --with python-multipart --with pillow --with tensorflow --with numpy python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

**Option B — [Conda](https://docs.conda.io/) (untested).** These commands use the environment name and file in this branch. **TODO:** Verify environment creation and startup on a clean installation. Run the first command only when creating the environment.

```bash
conda env create -f config/environment.yml
conda activate nutrify
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

**3. Open the local app.** Wait for `Application startup complete`. Visit [Nutrify](http://127.0.0.1:8000/) or [Swagger UI](http://127.0.0.1:8000/docs). To try prediction without signing in, go to [Testing](#testing). Press **Ctrl+C** to stop the server.

**Port 8000 busy?** Change `--port 8000` to `--port 8765` in the command you chose. Use `http://127.0.0.1:8765` in the browser, Supabase Auth settings, and test requests below.

Model weights and USDA raw data live on [Hugging Face](https://huggingface.co/PaingLinHtike/nutrify-models), not in Git, so cloning stays fast. Download them before starting:

```bash
pip install huggingface_hub
python scripts/download_models.py
```

Use `--include-source` for the optional `.pt` checkpoint and `--include-raw` for the USDA raw CSVs. A fresh clone will not run until the runtime models are downloaded. YOLO weights are AGPL-3.0; see the Hugging Face model card.

## Environment Configuration (.env)

**The web app does not automatically read `.env`.** Local prediction needs no credentials. The browser reads two JavaScript settings that are already present in [frontend/auth.html](frontend/auth.html) and [frontend/index.html](frontend/index.html).

**Supabase setup (untested):** The following steps reflect the repository configuration. Use your own project and non-sensitive test photos. The [storage migration](supabase/migrations/20260819000000_food_images_bucket.sql) creates a public bucket.

1. Create a Supabase project, enable email/password sign-in, and set the Auth site URL to your app's origin, such as `http://127.0.0.1:8000`. If email confirmation is enabled, confirm the test account before signing in.
2. Apply the [database migrations](#database-schema) in order before registering users.
3. Replace the values of these settings in **both HTML files**, keeping the existing `const` or `var` declarations. Use the same project URL and browser-safe publishable or legacy anon key in both places:

```js
const SUPABASE_URL = "https://<project-ref>.supabase.co";
const SUPABASE_ANON_KEY = "<publishable-or-anon-key>";
```

The following `.env`-style placeholders are for **optional Python utilities only**. Set them in the process environment or load them with your own environment manager. Creating a `.env` file alone has no effect on those scripts.

```dotenv
# Direct PostgreSQL utilities
DB_HOST=<database-host>
DB_PORT=<database-port>
DB_NAME=<database-name>
DB_USER=<database-user>
DB_PASSWORD=<database-password>

# Legacy Google storage and spreadsheet utilities
GOOGLE_SERVICE_ACCOUNT_JSON=<service-account-json>
TEST_NUTRIFY_ENV_VAR=<test-mode-flag>
```

[config/database.py](config/database.py) and [scripts/connect_to_db.py](scripts/connect_to_db.py) read the `DB_*` settings. [google_credentials.py](google_credentials.py) reads the service-account JSON. [utils.py](utils.py) and [save_to_gsheets.py](save_to_gsheets.py) check the test flag. Keep database passwords, service-account credentials, and Supabase service-role keys out of browser code and version control.

## Database Schema

Run these SQL files in the Supabase SQL Editor in order:

1. [20260812121045_complete_schema.sql](supabase/migrations/20260812121045_complete_schema.sql) — tables, indexes, policies, and seed records.
2. [20260817000000_fix_user_profiles_rls.sql](supabase/migrations/20260817000000_fix_user_profiles_rls.sql) — profile permissions and an `auth.users` trigger that creates a profile on registration.
3. [20260819000000_food_images_bucket.sql](supabase/migrations/20260819000000_food_images_bucket.sql) — storage bucket, object policies, and meal/image indexes.

Supabase supplies `auth.users`. The first migration defines these ten application tables:

| Table | Key fields and relationships |
| --- | --- |
| `user_profiles` | `id` references `auth.users.id`. Stores measurements, dietary preferences, and daily goals. |
| `food_images` | `user_id`, `image_url`, dimensions, label, confidence, and source. |
| `meals` | `user_id`, `meal_type`, `food_name`, `serving_size_g`, nutrients, and `logged_at`. Optional `image_id` references `food_images.id` and becomes null when the image row is deleted. |
| `water_logs` | `user_id`, `amount_ml`, and `logged_at`. |
| `daily_summaries` | Unique `(user_id, date)` pair with daily totals, meal count, and goal flags. |
| `food_nutrition` | `food_name` is the primary key. Stores per-100 g nutrition for corrections and fallback lookups. |
| `user_allergies` | Unique `(user_id, allergen)` pairs. |
| `user_diseases` | Unique `(user_id, disease)` pairs. |
| `allergen_foods` | Unique `allergen` and an array of food keywords. |
| `food_metadata` | Separate upload log with a unique text `image_id`, dimensions, source, and label. |

The migrations enable row-level security on seven user-owned tables. **Photo access is separate.** The [storage migration](supabase/migrations/20260819000000_food_images_bucket.sql) creates `food-images` with `public = true` and adds a public read policy. Its upload and delete policies restrict authenticated users to their own `uploads/{user_id}/` folder. The [upload helper](frontend/upload.js) calls `getPublicUrl()` and stores that URL in `food_images.image_url`.

The migration uses `ON CONFLICT (id) DO NOTHING`, so it leaves an existing bucket's public flag unchanged. Check the bucket and policies in your own Supabase project. No live project's access settings were verified.

## Testing

**1. Check startup.** Confirm the terminal reports both Keras models, the ONNX session, and 95 nutrition records. Open `/docs` and check that both Nutrify prediction routes appear.

**2. Test both routes.** With the server running, open a second terminal at the repository root. Use `curl.exe` in Windows PowerShell if `curl` is an alias.

```bash
curl -F "file=@sample_food_images/chicken-wings.jpg" http://127.0.0.1:8000/predict
curl -F "file=@sample_food_images/chicken-wings.jpg" http://127.0.0.1:8000/predict-yolo
```

Check for HTTP 200, `is_food: true`, a `prediction`, a `confidence` score, and three `top_predictions`. For a recognized food with a CSV match, `nutrition` contains per-100 g values. Otherwise it is `null`. Individual predictions are smoke tests, not accuracy measurements.

**3. Check error handling.** Run these requests without the required `file` field. Both should return HTTP 422.

```bash
curl -i -X POST http://127.0.0.1:8000/predict
curl -i -X POST http://127.0.0.1:8000/predict-yolo
```

Repeat the two photo requests from step 2 with `file=@frontend/logo.png` to test the non-food path. For a score below 0.5, `/predict` returns HTTP 400 and `/predict-yolo` returns HTTP 200 so the camera can continue scanning. Both include `is_food: false`.

**4. Check the standalone camera classifier (optional).** This runs the [OpenCV tester](scripts/realtime_food_detection.py) on all seven sample images without Supabase or a webcam:

```bash
uv run --isolated --no-project --python 3.11 --with onnxruntime --with numpy --with opencv-python python -X utf8 scripts/realtime_food_detection.py --samples
```

Expect one label and score per image. This script skips the binary filter and resizes images with OpenCV, while the API uses Pillow. Predictions can differ. The UTF-8 flag lets Windows terminals handle the script's output.

**5. TODO — verify the authenticated Supabase workflow.** Apply the migrations in a test project, register and sign in, save a meal using a non-sensitive photo, add water, and reload. Check the portion and totals in Dashboard and History and the meal count in Statistics. Verify that a second account cannot read the first account's meal records. Test public photo access separately.

## Limitations

- Each classifier selects one of 100 labels for the whole image. Mixed dishes, multiple foods, and unfamiliar items can produce misleading suggestions. Check the label before saving.
- Six model labels have no CSV match: `chicken_breast`, `grapefruit`, `ham`, `mozzarella_cheese`, `pasta`, and `tofu`. The supplied `food_nutrition` seed also lacks these keys. A separate provolone entry accounts for the extra CSV row.
- Nutrient estimates depend on the selected food and user-entered portion. Cooking methods and added ingredients can change the actual values. These estimates are for tracking, not medical advice.
- Inference endpoints accept requests without authentication.
- **Saved photos are public under the supplied storage configuration.** Anyone with a public photo URL can view it without signing in, even when the meal row is protected. Use only non-sensitive photos.

## Future Improvements

- Add verified nutrition values for the six missing labels and test coverage across the CSV, aliases, and SQL seed.
- Publish reproducible evaluation splits and compare the Keras, PyTorch, and ONNX results using the same preprocessing as the deployed routes.
- Automate the API and account-isolation checks. Add authenticated inference and upload limits.
- **TODO — private photos:** Make `food-images` private, remove the public read policy, and authorize reads by owner. Store object paths and issue short-lived signed URLs after checking access.

## Contributors

[PaingLinHtike](https://github.com/PaingLinHtike) is listed on the [repository contributors page](https://github.com/PaingLinHtike/Nutrify/graphs/contributors). The `100-food` branch records commits under the author names `PaingLinHtike` and `Paing Lin Htike`.

## Contact Information

Report bugs or request features through [Nutrify GitHub Issues](https://github.com/PaingLinHtike/Nutrify/issues). Include the branch, Python version, and steps to reproduce. Remove credentials, private photos, and personal health information.

**TODO:** Add a public project email address if the maintainer designates one.
