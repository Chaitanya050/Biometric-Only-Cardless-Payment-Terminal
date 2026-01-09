import 'package:flutter/material.dart';
import 'package:wallet_app/utils/theme.dart';

class KYCScreen extends StatelessWidget {
  const KYCScreen({super.key});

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
                  'KYC Verification',
                  style: TextStyle(
                    fontSize: 32,
                    fontWeight: FontWeight.bold,
                    color: AppTheme.textPrimary,
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  'Upload your ID and selfie for verification',
                  style: TextStyle(
                    fontSize: 16,
                    color: AppTheme.textSecondary,
                  ),
                ),
                const SizedBox(height: 48),
                // ID Type Selection
                DropdownButtonFormField<String>(
                  decoration: InputDecoration(
                    labelText: 'ID Type',
                    labelStyle: const TextStyle(color: AppTheme.textSecondary),
                    filled: true,
                    fillColor: AppTheme.darkCard,
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                  items: ['AADHAAR', 'PAN', 'PASSPORT']
                      .map((type) => DropdownMenuItem(value: type, child: Text(type)))
                      .toList(),
                  onChanged: (value) {},
                ),
                const SizedBox(height: 24),
                TextField(
                  style: const TextStyle(color: AppTheme.textPrimary),
                  decoration: InputDecoration(
                    labelText: 'ID Number',
                    labelStyle: const TextStyle(color: AppTheme.textSecondary),
                    filled: true,
                    fillColor: AppTheme.darkCard,
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                ),
                const SizedBox(height: 32),
                // Upload ID Document
                Container(
                  padding: const EdgeInsets.all(24),
                  decoration: AppTheme.glassCard,
                  child: Column(
                    children: [
                      const Icon(Icons.upload_file, size: 48, color: AppTheme.neonBlue),
                      const SizedBox(height: 16),
                      const Text(
                        'Upload ID Document',
                        style: TextStyle(
                          color: AppTheme.textPrimary,
                          fontSize: 16,
                        ),
                      ),
                      const SizedBox(height: 8),
                      ElevatedButton(
                        onPressed: () {
                          // TODO: Implement file picker
                        },
                        child: const Text('Choose File'),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 24),
                // Upload Selfie
                Container(
                  padding: const EdgeInsets.all(24),
                  decoration: AppTheme.glassCard,
                  child: Column(
                    children: [
                      const Icon(Icons.camera_alt, size: 48, color: AppTheme.neonPink),
                      const SizedBox(height: 16),
                      const Text(
                        'Upload Selfie',
                        style: TextStyle(
                          color: AppTheme.textPrimary,
                          fontSize: 16,
                        ),
                      ),
                      const SizedBox(height: 8),
                      ElevatedButton(
                        onPressed: () {
                          // TODO: Implement camera
                        },
                        child: const Text('Take Photo'),
                      ),
                    ],
                  ),
                ),
                const Spacer(),
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton(
                    onPressed: () {
                      // TODO: Submit KYC
                      Navigator.pushReplacementNamed(context, '/enroll');
                    },
                    child: const Text('Submit KYC'),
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

