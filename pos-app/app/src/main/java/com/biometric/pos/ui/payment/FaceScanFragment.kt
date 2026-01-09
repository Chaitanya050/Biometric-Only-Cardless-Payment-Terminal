package com.biometric.pos.ui.payment

import android.Manifest
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.Rect
import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import androidx.camera.core.*
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.core.content.ContextCompat
import androidx.fragment.app.Fragment
import androidx.lifecycle.lifecycleScope
import com.biometric.pos.databinding.FragmentFaceScanBinding
import com.biometric.pos.face.BehavioralLivenessDetector
import com.biometric.pos.face.FaceDetectionHelper
import com.biometric.pos.face.FaceEmbeddingExtractor
import com.biometric.pos.network.getPOSApiService
import android.graphics.BitmapFactory
import kotlinx.coroutines.launch
import java.util.concurrent.Executors

class FaceScanFragment : Fragment() {

    private var _binding: FragmentFaceScanBinding? = null
    private val binding get() = _binding!!
    private var cameraProvider: ProcessCameraProvider? = null
    private var imageAnalyzer: ImageAnalysis? = null
    
    // Face detection and processing
    private var faceDetectionHelper: FaceDetectionHelper? = null
    private var behavioralLivenessDetector: BehavioralLivenessDetector? = null
    private var faceEmbeddingExtractor: FaceEmbeddingExtractor? = null
    
    // Challenge state
    private var currentChallenge = BehavioralLivenessDetector.ChallengeType.BLINK_TWICE
    private var challengeCompleted = false
    private var faceEmbedding: FloatArray? = null
    
    // API
    private val apiService = getPOSApiService()
    
    // Amount and account from previous screen
    private var amount: Double = 0.0
    private var accountNumber: String = ""
    private var merchantId: String = "MERCHANT001"

    override fun onCreateView(
        inflater: LayoutInflater,
        container: ViewGroup?,
        savedInstanceState: Bundle?
    ): View {
        _binding = FragmentFaceScanBinding.inflate(inflater, container, false)
        return binding.root
    }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)

        // Get arguments
        arguments?.let {
            amount = it.getDouble("amount", 0.0)
            accountNumber = it.getString("account_number", "")
        }

        // Initialize face detection
        faceDetectionHelper = FaceDetectionHelper(requireContext())
        behavioralLivenessDetector = BehavioralLivenessDetector()
        // Note: Face embedding extractor requires model file path
        // faceEmbeddingExtractor = FaceEmbeddingExtractor("path/to/model.tflite")

        if (allPermissionsGranted()) {
            startCamera()
        } else {
            requestPermissions(arrayOf(Manifest.permission.CAMERA), REQUEST_CODE_PERMISSIONS)
        }

        binding.btnCancel.setOnClickListener {
            requireActivity().onBackPressed()
        }

        binding.btnRetry.setOnClickListener {
            resetChallenge()
        }

        startBehavioralChallenge()
    }

    private fun startBehavioralChallenge() {
        challengeCompleted = false
        behavioralLivenessDetector?.reset()
        
        when (currentChallenge) {
            BehavioralLivenessDetector.ChallengeType.BLINK_TWICE -> {
                binding.tvChallenge.text = "Challenge: Blink twice"
            }
            BehavioralLivenessDetector.ChallengeType.TURN_HEAD_LEFT -> {
                binding.tvChallenge.text = "Challenge: Turn head left"
            }
            BehavioralLivenessDetector.ChallengeType.TURN_HEAD_RIGHT -> {
                binding.tvChallenge.text = "Challenge: Turn head right"
            }
        }
        binding.tvStatus.text = "Position your face in the frame"
        binding.progressBar.progress = 0
    }
    
    private fun resetChallenge() {
        challengeCompleted = false
        faceEmbedding = null
        startBehavioralChallenge()
    }

    private fun allPermissionsGranted() = ContextCompat.checkSelfPermission(
        requireContext(),
        Manifest.permission.CAMERA
    ) == PackageManager.PERMISSION_GRANTED

    private fun startCamera() {
        val cameraProviderFuture = ProcessCameraProvider.getInstance(requireContext())

        cameraProviderFuture.addListener({
            cameraProvider = cameraProviderFuture.get()

            // Image Analysis for face detection and liveness
            imageAnalyzer = ImageAnalysis.Builder()
                .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                .build()
                .also {
                    it.setAnalyzer(Executors.newSingleThreadExecutor()) { image ->
                        analyzeImage(image)
                    }
                }

            val preview = Preview.Builder().build().also {
                it.setSurfaceProvider(binding.previewView.surfaceProvider)
            }

            val cameraSelector = CameraSelector.DEFAULT_FRONT_CAMERA

            try {
                cameraProvider?.unbindAll()
                cameraProvider?.bindToLifecycle(
                    viewLifecycleOwner,
                    cameraSelector,
                    preview,
                    imageAnalyzer
                )
            } catch (exc: Exception) {
                // Handle error
            }
        }, ContextCompat.getMainExecutor(requireContext()))
    }

    private fun analyzeImage(image: ImageProxy) {
        try {
            // 1. Detect face landmarks
            val faceResult = faceDetectionHelper?.detectFaceLandmarks(image)
            
            if (faceResult?.hasFace == true && faceResult.landmarks != null) {
                // Update UI on main thread
                requireActivity().runOnUiThread {
                    binding.tvStatus.text = "Face detected"
                }
                
                // 2. Check behavioral challenge
                val challengeResult = when (currentChallenge) {
                    BehavioralLivenessDetector.ChallengeType.BLINK_TWICE -> {
                        behavioralLivenessDetector?.checkBlinkChallenge(faceResult.landmarks)
                    }
                    BehavioralLivenessDetector.ChallengeType.TURN_HEAD_LEFT,
                    BehavioralLivenessDetector.ChallengeType.TURN_HEAD_RIGHT -> {
                        behavioralLivenessDetector?.checkHeadTurnChallenge(
                            faceResult.landmarks,
                            currentChallenge
                        )
                    }
                }
                
                // Update progress
                challengeResult?.let { result ->
                    requireActivity().runOnUiThread {
                        binding.progressBar.progress = (result.progress * 100).toInt()
                    }
                    
                    if (result.completed && !challengeCompleted) {
                        challengeCompleted = true
                        requireActivity().runOnUiThread {
                            binding.tvStatus.text = "Challenge completed! Processing..."
                        }
                        
                        // 3. Extract face embedding
                        extractAndProcessFace(image, faceResult.landmarks)
                    }
                }
            } else {
                requireActivity().runOnUiThread {
                    binding.tvStatus.text = "Position your face in the frame"
                }
            }
        } catch (e: Exception) {
            e.printStackTrace()
        } finally {
            image.close()
        }
    }
    
    private fun extractAndProcessFace(
        image: ImageProxy,
        landmarks: List<com.google.mediapipe.formats.proto.LandmarkProto.NormalizedLandmark>
    ) {
        lifecycleScope.launch {
            try {
                // Convert image to bitmap
                val bitmap = imageProxyToBitmap(image) ?: return@launch
                
                // Calculate face bounding box from landmarks
                val faceBox = calculateFaceBox(landmarks, bitmap.width, bitmap.height)
                
                // Extract embedding (if model is available)
                val embedding = if (faceEmbeddingExtractor != null) {
                    faceEmbeddingExtractor?.extractEmbedding(bitmap, faceBox)
                } else {
                    // Fallback: Generate prototype embedding
                    generatePrototypeEmbedding(bitmap, faceBox)
                }
                
                if (embedding != null) {
                    faceEmbedding = embedding
                    // 4. Send to backend for payment processing
                    processPayment(embedding)
                } else {
                    requireActivity().runOnUiThread {
                        binding.tvStatus.text = "Failed to extract face features"
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
                requireActivity().runOnUiThread {
                    binding.tvStatus.text = "Error: ${e.message}"
                }
            }
        }
    }
    
    private fun imageProxyToBitmap(imageProxy: ImageProxy): Bitmap? {
        val buffer: java.nio.ByteBuffer = imageProxy.planes[0].buffer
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
    
    private fun calculateFaceBox(
        landmarks: List<com.google.mediapipe.formats.proto.LandmarkProto.NormalizedLandmark>,
        imageWidth: Int,
        imageHeight: Int
    ): Rect {
        var minX = Float.MAX_VALUE
        var minY = Float.MAX_VALUE
        var maxX = Float.MIN_VALUE
        var maxY = Float.MIN_VALUE
        
        landmarks.forEach { landmark ->
            minX = kotlin.math.min(minX, landmark.x)
            minY = kotlin.math.min(minY, landmark.y)
            maxX = kotlin.math.max(maxX, landmark.x)
            maxY = kotlin.math.max(maxY, landmark.y)
        }
        
        val padding = 0.1f // 10% padding
        val width = (maxX - minX) * imageWidth
        val height = (maxY - minY) * imageHeight
        val paddingX = width * padding
        val paddingY = height * padding
        
        return Rect(
            ((minX * imageWidth - paddingX).toInt()).coerceAtLeast(0),
            ((minY * imageHeight - paddingY).toInt()).coerceAtLeast(0),
            ((maxX * imageWidth + paddingX).toInt()).coerceAtMost(imageWidth),
            ((maxY * imageHeight + paddingY).toInt()).coerceAtMost(imageHeight)
        )
    }
    
    private fun generatePrototypeEmbedding(bitmap: Bitmap, faceBox: Rect): FloatArray {
        // Prototype embedding generation (replace with real model)
        val embedding = FloatArray(512)
        val faceRegion = Bitmap.createBitmap(
            bitmap,
            faceBox.left,
            faceBox.top,
            faceBox.width(),
            faceBox.height()
        )
        val resized = Bitmap.createScaledBitmap(faceRegion, 64, 64, true)
        
        // Generate deterministic hash-like embedding
        var hash = 0
        for (i in 0 until resized.width) {
            for (j in 0 until resized.height) {
                hash += resized.getPixel(i, j)
            }
        }
        
        // Use hash as seed for deterministic embedding
        val random = java.util.Random(hash.toLong())
        for (i in embedding.indices) {
            embedding[i] = random.nextGaussian().toFloat()
        }
        
        // Normalize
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
        
        return embedding
    }
    
    private fun processPayment(embedding: FloatArray) {
        lifecycleScope.launch {
            try {
                requireActivity().runOnUiThread {
                    binding.tvStatus.text = "Processing payment..."
                }
                
                val response = apiService.processFaceScanPayment(
                    accountNumber = accountNumber,
                    merchantId = merchantId,
                    amount = amount,
                    faceEmbedding = embedding.toList()
                )
                
                if (response.isSuccessful && response.body()?.success == true) {
                    requireActivity().runOnUiThread {
                        binding.tvStatus.text = "Payment successful!"
                        // Navigate to success screen
                        // findNavController().navigate(R.id.action_faceScanFragment_to_paymentResultFragment)
                    }
                } else {
                    requireActivity().runOnUiThread {
                        binding.tvStatus.text = "Payment failed: ${response.message()}"
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
                requireActivity().runOnUiThread {
                    binding.tvStatus.text = "Error: ${e.message}"
                }
            }
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        if (requestCode == REQUEST_CODE_PERMISSIONS) {
            if (allPermissionsGranted()) {
                startCamera()
            }
        }
    }

    override fun onDestroyView() {
        super.onDestroyView()
        cameraProvider?.unbindAll()
        faceDetectionHelper?.close()
        faceEmbeddingExtractor?.close()
        _binding = null
    }

    companion object {
        private const val REQUEST_CODE_PERMISSIONS = 10
    }
}

