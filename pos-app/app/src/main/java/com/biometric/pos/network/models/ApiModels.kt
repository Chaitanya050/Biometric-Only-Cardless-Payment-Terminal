package com.biometric.pos.network.models

data class PaymentMode(
    val mode_id: String,
    val mode_name: String,
    val mode_code: String,
    val enabled: Boolean
)

data class FaceScanPaymentRequest(
    val face_embedding: List<Float>
)

data class PaymentResponse(
    val success: Boolean,
    val transaction_id: String?,
    val message: String?
)

data class DeviceRegisterRequest(
    val device_id: String,
    val merchant_id: String,
    val device_name: String,
    val device_type: String
)

data class DeviceRegisterResponse(
    val success: Boolean,
    val device_id: String,
    val message: String
)

data class CachedTransaction(
    val cache_id: String,
    val transaction_id: String,
    val merchant_id: String,
    val amount: Double,
    val payment_mode: String,
    val status: String,
    val timestamp: String
)

