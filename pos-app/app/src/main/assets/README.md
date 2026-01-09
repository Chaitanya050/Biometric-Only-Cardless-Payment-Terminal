# MediaPipe Model Assets

## Face Landmarker Model

Place the MediaPipe Face Landmarker model file here.

### Download Instructions

1. Download the face landmarker model from MediaPipe:
   ```bash
   # Option 1: Download directly
   wget https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
   
   # Option 2: Use MediaPipe Model Maker
   # Follow: https://developers.google.com/mediapipe/solutions/vision/face_landmarker
   ```

2. Place the file in this directory:
   ```
   pos-app/app/src/main/assets/face_landmarker.task
   ```

3. The model will be automatically loaded by `FaceDetectionHelper.kt`

### Model Specifications

- **Model Name**: face_landmarker.task
- **Input Size**: Variable (handled by MediaPipe)
- **Output**: 468 facial landmarks
- **Format**: MediaPipe Task format (.task)

### Alternative: Use MediaPipe Solution

If you prefer not to bundle the model, you can use MediaPipe's solution API which downloads models automatically:

```kotlin
// In FaceDetectionHelper.kt, use solution API instead
val options = FaceLandmarkerOptions.builder()
    .setBaseOptions(BaseOptions.builder()
        .setModelAssetPath("face_landmarker.task")  // Or use solution
        .build())
    .build()
```

### For Development/Testing

If the model file is not available, the app will gracefully handle the missing model and use fallback detection methods.

