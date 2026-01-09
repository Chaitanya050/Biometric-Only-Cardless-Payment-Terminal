import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/api_models.dart';

class ApiService {
  // For real device: Use your computer's IP address (e.g., 'http://192.168.1.100:8001')
  // For emulator: Use 'http://10.0.2.2:8001'
  // TODO: Update this with your computer's IP address before building APK
  static const String baseUrl = 'http://192.168.1.100:8001'; // CHANGE THIS TO YOUR IP
  
  // Headers
  Map<String, String> getHeaders({String? token}) {
    final headers = {
      'Content-Type': 'application/json',
    };
    if (token != null) {
      headers['Authorization'] = 'Bearer $token';
    }
    return headers;
  }

  // Auth APIs
  Future<RegisterResponse> register(RegisterRequest request) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/register'),
      headers: getHeaders(),
      body: jsonEncode(request.toJson()),
    );
    
    if (response.statusCode == 200) {
      return RegisterResponse.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('Registration failed: ${response.body}');
    }
  }

  Future<LoginResponse> login(LoginRequest request) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/login'),
      headers: getHeaders(),
      body: jsonEncode(request.toJson()),
    );
    
    if (response.statusCode == 200) {
      return LoginResponse.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('Login failed: ${response.body}');
    }
  }

  // KYC APIs
  Future<KYCSubmitResponse> submitKYC({
    required String token,
    required String idType,
    required String idNumber,
    required List<int> idDocumentBytes,
    required List<int> selfieBytes,
  }) async {
    var request = http.MultipartRequest(
      'POST',
      Uri.parse('$baseUrl/kyc/submit'),
    );
    
    request.headers.addAll(getHeaders(token: token));
    request.fields['id_type'] = idType;
    request.fields['id_number'] = idNumber;
    request.files.add(
      http.MultipartFile.fromBytes(
        'id_document',
        idDocumentBytes,
        filename: 'id_document.jpg',
      ),
    );
    request.files.add(
      http.MultipartFile.fromBytes(
        'selfie',
        selfieBytes,
        filename: 'selfie.jpg',
      ),
    );
    
    final streamedResponse = await request.send();
    final response = await http.Response.fromStream(streamedResponse);
    
    if (response.statusCode == 200) {
      return KYCSubmitResponse.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('KYC submission failed: ${response.body}');
    }
  }

  // Bank Linking APIs
  Future<LinkBankResponse> linkBank({
    required String token,
    required LinkBankRequest request,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/wallet/link-bank'),
      headers: getHeaders(token: token),
      body: jsonEncode(request.toJson()),
    );
    
    if (response.statusCode == 200) {
      return LinkBankResponse.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('Bank linking failed: ${response.body}');
    }
  }

  Future<List<LinkedBankResponse>> getLinkedBanks(String token) async {
    final response = await http.get(
      Uri.parse('$baseUrl/wallet/linked-banks'),
      headers: getHeaders(token: token),
    );
    
    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => LinkedBankResponse.fromJson(json)).toList();
    } else {
      throw Exception('Failed to get linked banks: ${response.body}');
    }
  }

  // Biometric Enrollment
  Future<BiometricEnrollResponse> enrollBiometric({
    required String token,
    required String accountNumber,
    required List<double> faceEmbedding,
  }) async {
    final response = await http.post(
      Uri.parse('http://localhost:8000/biometric/enroll'), // Bank Backend
      headers: getHeaders(token: token),
      body: jsonEncode({
        'user_id': token, // Use user_id from token
        'account_number': accountNumber,
        'face_embedding': faceEmbedding,
      }),
    );
    
    if (response.statusCode == 200) {
      return BiometricEnrollResponse.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('Biometric enrollment failed: ${response.body}');
    }
  }

  // Transactions
  Future<List<TransactionView>> getTransactions({
    required String token,
    int limit = 50,
  }) async {
    final response = await http.get(
      Uri.parse('$baseUrl/wallet/transactions/view?limit=$limit'),
      headers: getHeaders(token: token),
    );
    
    if (response.statusCode == 200) {
      final List<dynamic> data = jsonDecode(response.body);
      return data.map((json) => TransactionView.fromJson(json)).toList();
    } else {
      throw Exception('Failed to get transactions: ${response.body}');
    }
  }

  // Account Balance
  Future<BalanceResponse> getBalance({
    required String accountNumber,
  }) async {
    final response = await http.get(
      Uri.parse('http://localhost:8000/account/balance?account_number=$accountNumber'),
      headers: getHeaders(),
    );
    
    if (response.statusCode == 200) {
      return BalanceResponse.fromJson(jsonDecode(response.body));
    } else {
      throw Exception('Failed to get balance: ${response.body}');
    }
  }
}

