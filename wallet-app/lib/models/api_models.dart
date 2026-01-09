class RegisterRequest {
  final String phoneNumber;
  final String email;
  final String fullName;
  final String password;

  RegisterRequest({
    required this.phoneNumber,
    required this.email,
    required this.fullName,
    required this.password,
  });

  Map<String, dynamic> toJson() => {
        'phone_number': phoneNumber,
        'email': email,
        'full_name': fullName,
        'password': password,
      };
}

class RegisterResponse {
  final bool success;
  final String userId;
  final String message;

  RegisterResponse({
    required this.success,
    required this.userId,
    required this.message,
  });

  factory RegisterResponse.fromJson(Map<String, dynamic> json) => RegisterResponse(
        success: json['success'],
        userId: json['user_id'],
        message: json['message'],
      );
}

class LoginRequest {
  final String phoneNumber;
  final String password;

  LoginRequest({
    required this.phoneNumber,
    required this.password,
  });

  Map<String, dynamic> toJson() => {
        'phone_number': phoneNumber,
        'password': password,
      };
}

class LoginResponse {
  final String accessToken;
  final String tokenType;
  final String userId;
  final String fullName;

  LoginResponse({
    required this.accessToken,
    required this.tokenType,
    required this.userId,
    required this.fullName,
  });

  factory LoginResponse.fromJson(Map<String, dynamic> json) => LoginResponse(
        accessToken: json['access_token'],
        tokenType: json['token_type'],
        userId: json['user_id'],
        fullName: json['full_name'],
      );
}

class KYCSubmitResponse {
  final bool success;
  final String kycId;
  final String status;
  final String message;

  KYCSubmitResponse({
    required this.success,
    required this.kycId,
    required this.status,
    required this.message,
  });

  factory KYCSubmitResponse.fromJson(Map<String, dynamic> json) => KYCSubmitResponse(
        success: json['success'],
        kycId: json['kyc_id'],
        status: json['status'],
        message: json['message'],
      );
}

class LinkBankRequest {
  final String accountNumber;
  final String ifscCode;
  final String holderName;

  LinkBankRequest({
    required this.accountNumber,
    required this.ifscCode,
    required this.holderName,
  });

  Map<String, dynamic> toJson() => {
        'account_number': accountNumber,
        'ifsc_code': ifscCode,
        'holder_name': holderName,
      };
}

class LinkBankResponse {
  final bool success;
  final String linkedBankId;
  final String holderName;
  final String bankName;
  final String message;

  LinkBankResponse({
    required this.success,
    required this.linkedBankId,
    required this.holderName,
    required this.bankName,
    required this.message,
  });

  factory LinkBankResponse.fromJson(Map<String, dynamic> json) => LinkBankResponse(
        success: json['success'],
        linkedBankId: json['linked_bank_id'],
        holderName: json['holder_name'],
        bankName: json['bank_name'],
        message: json['message'],
      );
}

class LinkedBankResponse {
  final String linkedBankId;
  final String accountNumber;
  final String ifscCode;
  final String holderName;
  final String bankName;
  final String status;

  LinkedBankResponse({
    required this.linkedBankId,
    required this.accountNumber,
    required this.ifscCode,
    required this.holderName,
    required this.bankName,
    required this.status,
  });

  factory LinkedBankResponse.fromJson(Map<String, dynamic> json) => LinkedBankResponse(
        linkedBankId: json['linked_bank_id'],
        accountNumber: json['account_number'],
        ifscCode: json['ifsc_code'],
        holderName: json['holder_name'],
        bankName: json['bank_name'],
        status: json['status'],
      );
}

class BiometricEnrollResponse {
  final bool success;
  final String templateId;
  final String message;

  BiometricEnrollResponse({
    required this.success,
    required this.templateId,
    required this.message,
  });

  factory BiometricEnrollResponse.fromJson(Map<String, dynamic> json) => BiometricEnrollResponse(
        success: json['success'],
        templateId: json['template_id'],
        message: json['message'],
      );
}

class TransactionView {
  final String transactionId;
  final double amount;
  final String type;
  final String? merchantName;
  final String paymentMode;
  final String status;
  final DateTime timestamp;

  TransactionView({
    required this.transactionId,
    required this.amount,
    required this.type,
    this.merchantName,
    required this.paymentMode,
    required this.status,
    required this.timestamp,
  });

  factory TransactionView.fromJson(Map<String, dynamic> json) => TransactionView(
        transactionId: json['transaction_id'],
        amount: (json['amount'] as num).toDouble(),
        type: json['type'],
        merchantName: json['merchant_name'],
        paymentMode: json['payment_mode'],
        status: json['status'],
        timestamp: DateTime.parse(json['timestamp']),
      );
}

class BalanceResponse {
  final String accountNumber;
  final double balance;
  final String currency;

  BalanceResponse({
    required this.accountNumber,
    required this.balance,
    this.currency = 'INR',
  });

  factory BalanceResponse.fromJson(Map<String, dynamic> json) => BalanceResponse(
        accountNumber: json['account_number'],
        balance: (json['balance'] as num).toDouble(),
        currency: json['currency'] ?? 'INR',
      );
}

