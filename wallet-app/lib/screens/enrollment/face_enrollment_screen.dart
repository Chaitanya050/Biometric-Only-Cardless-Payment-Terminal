import 'package:flutter/material.dart';
import 'package:wallet_app/utils/theme.dart';

class FaceEnrollmentScreen extends StatefulWidget {
  const FaceEnrollmentScreen({super.key});

  @override
  State<FaceEnrollmentScreen> createState() => _FaceEnrollmentScreenState();
}

class _FaceEnrollmentScreenState extends State<FaceEnrollmentScreen> {
  bool isEnrolling = false;
  double progress = 0.0;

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
                // Camera Preview Placeholder
                Expanded(
                  child: Container(
                    decoration: AppTheme.glassCard,
                    child: Center(
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Container(
                            width: 200,
                            height: 200,
                            decoration: BoxDecoration(
                              shape: BoxShape.circle,
                              border: Border.all(
                                color: AppTheme.neonBlue,
                                width: 3,
                              ),
                            ),
                            child: const Icon(
                              Icons.face,
                              size: 100,
                              color: AppTheme.neonBlue,
                            ),
                          ),
                          const SizedBox(height: 32),
                          if (isEnrolling) ...[
                            const Text(
                              'Capturing face...',
                              style: TextStyle(
                                color: AppTheme.textPrimary,
                                fontSize: 18,
                              ),
                            ),
                            const SizedBox(height: 16),
                            LinearProgressIndicator(
                              value: progress,
                              backgroundColor: AppTheme.darkCard,
                              valueColor: const AlwaysStoppedAnimation<Color>(AppTheme.neonBlue),
                            ),
                          ] else
                            const Text(
                              'Position face in circle',
                              style: TextStyle(
                                color: AppTheme.textSecondary,
                                fontSize: 16,
                              ),
                            ),
                        ],
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 32),
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton(
                    onPressed: () {
                      // TODO: Implement face enrollment
                      setState(() {
                        isEnrolling = true;
                        progress = 0.5;
                      });
                      // Simulate enrollment
                      Future.delayed(const Duration(seconds: 2), () {
                        Navigator.pushReplacementNamed(context, '/link-bank');
                      });
                    },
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

