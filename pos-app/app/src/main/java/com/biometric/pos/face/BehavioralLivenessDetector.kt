package com.biometric.pos.face

import com.google.mediapipe.formats.proto.LandmarkProto

class BehavioralLivenessDetector {
    
    // Eye landmark indices (MediaPipe Face Mesh)
    private val LEFT_EYE_INDICES = listOf(33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246)
    private val RIGHT_EYE_INDICES = listOf(362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398)
    
    // Blink detection thresholds
    private val EAR_THRESHOLD = 0.25f
    private val EAR_CONSECUTIVE_FRAMES = 2
    
    // Head turn thresholds
    private val HEAD_YAW_THRESHOLD = 20.0f
    
    // State tracking
    private var blinkCount = 0
    private var consecutiveFramesBelowThreshold = 0
    private var lastEAR = 0.0f
    
    enum class ChallengeType {
        BLINK_TWICE,
        TURN_HEAD_LEFT,
        TURN_HEAD_RIGHT
    }
    
    data class ChallengeResult(
        val completed: Boolean,
        val progress: Float, // 0.0 to 1.0
        val details: Map<String, Any>
    )
    
    fun checkBlinkChallenge(landmarks: List<LandmarkProto.NormalizedLandmark>): ChallengeResult {
        val leftEAR = calculateEAR(landmarks, LEFT_EYE_INDICES)
        val rightEAR = calculateEAR(landmarks, RIGHT_EYE_INDICES)
        val avgEAR = (leftEAR + rightEAR) / 2.0f
        
        var blinked = false
        
        if (avgEAR < EAR_THRESHOLD) {
            consecutiveFramesBelowThreshold++
            if (consecutiveFramesBelowThreshold >= EAR_CONSECUTIVE_FRAMES && lastEAR >= EAR_THRESHOLD) {
                blinkCount++
                blinked = true
            }
        } else {
            consecutiveFramesBelowThreshold = 0
        }
        
        lastEAR = avgEAR
        val progress = (blinkCount / 2.0f).coerceIn(0.0f, 1.0f)
        
        return ChallengeResult(
            completed = blinkCount >= 2,
            progress = progress,
            details = mapOf(
                "blinked" to blinked,
                "blink_count" to blinkCount,
                "ear" to avgEAR
            )
        )
    }
    
    fun checkHeadTurnChallenge(
        landmarks: List<LandmarkProto.NormalizedLandmark>,
        challengeType: ChallengeType
    ): ChallengeResult {
        val yawAngle = calculateHeadYaw(landmarks)
        
        val completed = when (challengeType) {
            ChallengeType.TURN_HEAD_LEFT -> yawAngle < -HEAD_YAW_THRESHOLD
            ChallengeType.TURN_HEAD_RIGHT -> yawAngle > HEAD_YAW_THRESHOLD
            else -> false
        }
        
        return ChallengeResult(
            completed = completed,
            progress = if (completed) 1.0f else 0.0f,
            details = mapOf(
                "yaw_angle" to yawAngle,
                "turned_left" to (yawAngle < -HEAD_YAW_THRESHOLD),
                "turned_right" to (yawAngle > HEAD_YAW_THRESHOLD)
            )
        )
    }
    
    private fun calculateEAR(landmarks: List<LandmarkProto.NormalizedLandmark>, eyeIndices: List<Int>): Float {
        if (eyeIndices.size < 6) return 0.0f
        
        val eyePoints = eyeIndices.map { landmarks[it] }
        
        // Vertical distances
        val vertical1 = distance(eyePoints[1], eyePoints[5])
        val vertical2 = distance(eyePoints[2], eyePoints[4])
        
        // Horizontal distance
        val horizontal = distance(eyePoints[0], eyePoints[3])
        
        if (horizontal == 0.0f) return 0.0f
        
        return (vertical1 + vertical2) / (2.0f * horizontal)
    }
    
    private fun calculateHeadYaw(landmarks: List<LandmarkProto.NormalizedLandmark>): Float {
        if (landmarks.size < 455) return 0.0f
        
        val noseTip = landmarks[4]
        val leftFace = landmarks[234]
        val rightFace = landmarks[454]
        
        val leftDist = kotlin.math.abs(noseTip.x - leftFace.x)
        val rightDist = kotlin.math.abs(noseTip.x - rightFace.x)
        
        if (leftDist + rightDist == 0.0f) return 0.0f
        
        val ratio = (rightDist - leftDist) / (leftDist + rightDist)
        return ratio * 45.0f
    }
    
    private fun distance(p1: LandmarkProto.NormalizedLandmark, p2: LandmarkProto.NormalizedLandmark): Float {
        val dx = p1.x - p2.x
        val dy = p1.y - p2.y
        return kotlin.math.sqrt(dx * dx + dy * dy)
    }
    
    fun reset() {
        blinkCount = 0
        consecutiveFramesBelowThreshold = 0
        lastEAR = 0.0f
    }
}

