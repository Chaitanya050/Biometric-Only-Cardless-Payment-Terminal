import 'package:flutter/material.dart';
import 'package:camera/camera.dart';
import 'package:wallet_app/utils/theme.dart';
import 'package:wallet_app/services/api_service.dart';
import 'package:wallet_app/services/storage_service.dart';
import 'dart:io';

class FaceEnrollmentScreen extends StatefulWidget {
  const FaceEnrollmentScreen({super.key});

  @override
  State<FaceEnrollmentScreen> createState() => _FaceEnrollmentScreenState();
}

class _FaceEnrollmentScreenState extends State<FaceEnrollmentScreen> {
  CameraController? _cameraController;
  List<CameraDescription>? _cameras;
  bool _isInitialized = false;
  bool _isEnrolling = false;
  double _progress = 0.0;
  final _apiService = ApiService();
  final _storageService = StorageService();

  @override
  void initState() {
    super.initState();
    _initializeCamera();
  }

  Future<void> _initializeCamera() async {
    try {
      _cameras = await availableCameras();
      if (_cameras != null && _cameras!.isNotEmpty) {
        _cameraController = CameraController(
          _cameras![0],
          ResolutionPreset.high,
        );
        await _cameraController!.initialize();
        if (mounted) {
          setState(() {
            _isInitialized = true;
          });
        }
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Camera initialization failed: $e')),
        );
      }
    }
  }

  Future<void> _enrollFace() async {
    if (_cameraController == null || !_cameraController!.value.isInitialized) {
      return;
    }

    setState(() {
      _isEnrolling = true;
      _progress = 0.0;
    });

    try {
      // Capture image
      final image = await _cameraController!.takePicture();
      setState(() => _progress = 0.3);

      // TODO: Extract face embedding from image
      // For now, using a placeholder embedding
      // In production, use face detection and embedding extraction
      final embedding = List.generate(512, (i) => 0.0); // Placeholder

      setState(() => _progress = 0.6);

      // Get token and account number
      final token = await _storageService.getAccessToken();
      if (token == null) {
        throw Exception('Not authenticated');
      }

      // Get linked bank account (simplified - in production, get from storage)
      final linkedBanks = await _apiService.getLinkedBanks(token);
      if (linkedBanks.isEmpty) {
        throw Exception('No bank account linked. Please link a bank account first.');
      }

      final accountNumber = linkedBanks.first.accountNumber;

      setState(() => _progress = 0.8);

      // Enroll biometric
      final response = await _apiService.enrollBiometric(
        token: token,
        accountNumber: accountNumber,
        faceEmbedding: embedding,
      );

      setState(() => _progress = 1.0);

      if (response.success && mounted) {
        Navigator.pushReplacementNamed(context, '/link-bank');
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Face enrollment failed: $e'),
            backgroundColor: Colors.red,
          ),
        );
        setState(() {
          _isEnrolling = false;
        });
      }
    }
  }

  @override
  void dispose() {
    _cameraController?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [
              AppTheme.darkBackground,
              Color(0xFF151A35),
            ],
          ),
        ),
        child: SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(24.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                IconButton(
                  icon: const Icon(Icons.arrow_back, color: AppTheme.textPrimary),
                  onPressed: () => Navigator.pop(context),
                ),
                const SizedBox(height: 32),
                const Text(
                  'Face Enrollment',
                  style: TextStyle(
                    fontSize: 32,
                    fontWeight: FontWeight.bold,
                    color: AppTheme.textPrimary,
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  'Position your face in the frame',
                  style: TextStyle(
                    fontSize: 16,
                    color: AppTheme.textSecondary,
                  ),
                ),
                const SizedBox(height: 48),
                Expanded(
                  child: Container(
                    decoration: AppTheme.glassCard,
                    child: _isInitialized && _cameraController != null
                        ? ClipRRect(
                            borderRadius: BorderRadius.circular(20),
                            child: Stack(
                              children: [
                                CameraPreview(_cameraController!),
                                Center(
                                  child: Container(
                                    width: 200,
                                    height: 200,
                                    decoration: BoxDecoration(
                                      shape: BoxShape.circle,
                                      border: Border.all(
                                        color: AppTheme.neonBlue,
                                        width: 3,
                                      ),
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          )
                        : const Center(
                            child: CircularProgressIndicator(),
                          ),
                  ),
                ),
                const SizedBox(height: 32),
                if (_isEnrolling) ...[
                  const Text(
                    'Capturing face...',
                    style: TextStyle(
                      color: AppTheme.textPrimary,
                      fontSize: 18,
                    ),
                  ),
                  const SizedBox(height: 16),
                  LinearProgressIndicator(
                    value: _progress,
                    backgroundColor: AppTheme.darkCard,
                    valueColor: const AlwaysStoppedAnimation<Color>(AppTheme.neonBlue),
                  ),
                ],
                const SizedBox(height: 16),
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton(
                    onPressed: _isEnrolling || !_isInitialized ? null : _enrollFace,
                    child: const Text('Enroll Face'),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

