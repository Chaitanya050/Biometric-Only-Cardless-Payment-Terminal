package com.biometric.pos.face

import android.graphics.Bitmap
import android.graphics.Matrix
import org.tensorflow.lite.Interpreter
import java.io.FileInputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.MappedByteBuffer
import java.nio.channels.FileChannel

class FaceEmbeddingExtractor(private val modelPath: String) {
    
    private var interpreter: Interpreter? = null
    private val embeddingDim = 512
    private val inputSize = 112 // Standard face recognition input size
    
    init {
        loadModel()
    }
    
    private fun loadModel() {
        try {
            val modelBuffer = loadModelFile(modelPath)
            interpreter = Interpreter(modelBuffer)
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }
    
    private fun loadModelFile(filePath: String): MappedByteBuffer {
        val fileDescriptor = java.io.FileInputStream(filePath).channel
        val startOffset = 0L
        val declaredLength = fileDescriptor.size()
        return fileDescriptor.map(FileChannel.MapMode.READ_ONLY, startOffset, declaredLength)
    }
    
    fun extractEmbedding(bitmap: Bitmap, faceBox: android.graphics.Rect): FloatArray? {
        return try {
            // Crop and preprocess face
            val croppedFace = cropFace(bitmap, faceBox)
            val resizedFace = Bitmap.createScaledBitmap(croppedFace, inputSize, inputSize, true)
            val preprocessed = preprocessBitmap(resizedFace)
            
            // Run inference
            val outputBuffer = ByteBuffer.allocateDirect(embeddingDim * 4) // 4 bytes per float
            outputBuffer.order(ByteOrder.nativeOrder())
            
            interpreter?.run(preprocessed, outputBuffer)
            
            // Convert to float array
            val embedding = FloatArray(embeddingDim)
            outputBuffer.rewind()
            outputBuffer.asFloatBuffer().get(embedding)
            
            // Normalize
            normalize(embedding)
            
            embedding
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }
    
    private fun cropFace(bitmap: Bitmap, faceBox: android.graphics.Rect): Bitmap {
        val x = faceBox.left.coerceAtLeast(0)
        val y = faceBox.top.coerceAtLeast(0)
        val width = (faceBox.width().coerceAtMost(bitmap.width - x))
        val height = (faceBox.height().coerceAtMost(bitmap.height - y))
        
        return Bitmap.createBitmap(bitmap, x, y, width, height)
    }
    
    private fun preprocessBitmap(bitmap: Bitmap): ByteBuffer {
        val inputBuffer = ByteBuffer.allocateDirect(1 * inputSize * inputSize * 3 * 4) // RGB, float32
        inputBuffer.order(ByteOrder.nativeOrder())
        
        val intValues = IntArray(inputSize * inputSize)
        bitmap.getPixels(intValues, 0, bitmap.width, 0, 0, bitmap.width, bitmap.height)
        
        var pixel = 0
        for (i in 0 until inputSize) {
            for (j in 0 until inputSize) {
                val value = intValues[pixel++]
                
                // Normalize to [-1, 1]
                inputBuffer.putFloat(((value shr 16 and 0xFF) / 255.0f - 0.5f) / 0.5f) // R
                inputBuffer.putFloat(((value shr 8 and 0xFF) / 255.0f - 0.5f) / 0.5f)  // G
                inputBuffer.putFloat((value and 0xFF) / 255.0f - 0.5f) / 0.5f)          // B
            }
        }
        
        return inputBuffer
    }
    
    private fun normalize(embedding: FloatArray) {
        var sum = 0.0f
        for (value in embedding) {
            sum += value * value
        }
        val norm = kotlin.math.sqrt(sum)
        if (norm > 0.0f) {
            for (i in embedding.indices) {
                embedding[i] /= norm
            }
        }
    }
    
    fun close() {
        interpreter?.close()
    }
}

