package com.biometric.pos.network

import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object RetrofitClient {
    // For real device: Use your computer's IP address (e.g., "http://192.168.1.100:8002/")
    // For emulator: Use "http://10.0.2.2:8002/"
    // TODO: Update this with your computer's IP address before building APK
    private const val BASE_URL = "http://192.168.1.100:8002/" // CHANGE THIS TO YOUR IP
    
    private val loggingInterceptor = HttpLoggingInterceptor().apply {
        level = HttpLoggingInterceptor.Level.BODY
    }
    
    private val okHttpClient = OkHttpClient.Builder()
        .addInterceptor(loggingInterceptor)
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .writeTimeout(30, TimeUnit.SECONDS)
        .build()
    
    private val retrofit = Retrofit.Builder()
        .baseUrl(BASE_URL)
        .client(okHttpClient)
        .addConverterFactory(GsonConverterFactory.create())
        .build()
    
    val posApiService: POSApiService = retrofit.create(POSApiService::class.java)
}

// Extension to get API service instance
fun getPOSApiService(): POSApiService = RetrofitClient.posApiService

