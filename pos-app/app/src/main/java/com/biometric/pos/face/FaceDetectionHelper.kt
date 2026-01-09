package com.biometric.pos.face

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.camera.core.ImageProxy
import com.google.mediapipe.formats.proto.LandmarkProto
import com.google.mediapipe.framework.image.MPImage
import com.google.mediapipe.tasks.core.BaseOptions
import com.google.mediapipe.tasks.vision.core.RunningMode
import com.google.mediapipe.tasks.vision.facelandmarker.FaceLandmarker
import com.google.mediapipe.tasks.vision.facelandmarker.FaceLandmarkerOptions
import java.nio.ByteBuffer

class FaceDetectionHelper(private val context: Context) {
    
    private var faceLandmarker: FaceLandmarker? = null
    
    init {
        initializeFaceLandmarker()
    }
    
    private fun initializeFaceLandmarker() {
        try {
            // Note: For production, place face_landmarker.task in assets/
            val baseOptions = BaseOptions.builder()
                .setModelAssetPath("face_landmarker.task")
                .build()
            
            val options = FaceLandmarkerOptions.builder()
                .setBaseOptions(baseOptions)
                .setOutputFaceBlendshapes(false)
                .setRunningMode(RunningMode.LIVE_STREAM)
                .setNumFaces(1)
                .setMinFaceDetectionConfidence(0.5f)
                .setMinFacePresenceConfidence(0.5f)
                .setMinTrackingConfidence(0.5f)
                .setResultListener { result, inputImage ->
                    // Results handled in analyzeImage
                }
                .build()
            
            faceLandmarker = FaceLandmarker.createFromOptions(context, options)
        } catch (e: Exception) {
            // If model file not found, faceLandmarker will be null
            e.printStackTrace()
        }
    }
    
    fun detectFaceLandmarks(imageProxy: ImageProxy): FaceLandmarkResult? {
        val bitmap = imageProxyToBitmap(imageProxy) ?: return null
        val mpImage = bitmapToMPImage(bitmap) ?: return null
        
        return try {
            val result = faceLandmarker?.detectForVideo(mpImage, System.currentTimeMillis())
            if (result != null && result.faceLandmarks().isNotEmpty()) {
                val landmarks = result.faceLandmarks()[0]
                FaceLandmarkResult(
                    landmarks = landmarks,
                    hasFace = true
                )
            } else {
                FaceLandmarkResult(landmarks = null, hasFace = false)
            }
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }
    
    private fun imageProxyToBitmap(imageProxy: ImageProxy): Bitmap? {
        val buffer: ByteBuffer = imageProxy.planes[0].buffer
        val bytes = ByteArray(buffer.remaining())
        buffer.get(bytes)
        
        return try {
            val yuvImage = android.graphics.YuvImage(
                bytes,
                android.graphics.ImageFormat.NV21,
                imageProxy.width,
                imageProxy.height,
                null
            )
            val out = java.io.ByteArrayOutputStream()
            yuvImage.compressToJpeg(
                android.graphics.Rect(0, 0, imageProxy.width, imageProxy.height),
                100,
                out
            )
            val imageBytes = out.toByteArray()
            android.graphics.BitmapFactory.decodeByteArray(imageBytes, 0, imageBytes.size)
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }
    
    private fun bitmapToMPImage(bitmap: Bitmap): MPImage? {
        return try {
            MPImage.fromBitmap(bitmap)
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }
    
    fun close() {
        faceLandmarker?.close()
    }
}

data class FaceLandmarkResult(
    val landmarks: List<LandmarkProto.NormalizedLandmark>?,
    val hasFace: Boolean
)

