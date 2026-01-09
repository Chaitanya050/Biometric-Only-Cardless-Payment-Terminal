package com.biometric.pos.network

import com.biometric.pos.network.models.*
import retrofit2.Response
import retrofit2.http.*

interface POSApiService {
    
    @GET("pos/payment-modes")
    suspend fun getPaymentModes(): Response<List<PaymentMode>>
    
    @POST("pos/payment/process-face-scan")
    suspend fun processFaceScanPayment(
        @Query("account_number") accountNumber: String,
        @Query("merchant_id") merchantId: String,
        @Query("amount") amount: Double,
        @Body request: FaceScanPaymentRequest
    ): Response<PaymentResponse>
    
    @POST("pos/device/register")
    suspend fun registerDevice(@Body request: DeviceRegisterRequest): Response<DeviceRegisterResponse>
    
    @GET("pos/transactions/cached")
    suspend fun getCachedTransactions(
        @Query("merchant_id") merchantId: String,
        @Query("limit") limit: Int = 50
    ): Response<List<CachedTransaction>>
}

// Extension function for easier API calls
suspend fun POSApiService.processFaceScanPayment(
    accountNumber: String,
    merchantId: String,
    amount: Double,
    faceEmbedding: List<Float>
): Response<PaymentResponse> {
    return processFaceScanPayment(
        accountNumber = accountNumber,
        merchantId = merchantId,
        amount = amount,
        request = FaceScanPaymentRequest(faceEmbedding = faceEmbedding)
    )
}

