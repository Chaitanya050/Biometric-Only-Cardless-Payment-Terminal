import 'package:flutter/material.dart';
import 'package:wallet_app/utils/theme.dart';

class ActionButtons extends StatelessWidget {
  const ActionButtons({super.key});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16.0),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceEvenly,
        children: [
          _ActionButton(
            icon: Icons.send,
            label: 'Send Money',
            color: AppTheme.neonBlue,
            onTap: () {
              // Navigate to send money
            },
          ),
          _ActionButton(
            icon: Icons.qr_code_scanner,
            label: 'Scan QR',
            color: AppTheme.neonPink,
            onTap: () {
              // Navigate to QR scanner
            },
          ),
          _ActionButton(
            icon: Icons.history,
            label: 'History',
            color: AppTheme.neonBlue,
            onTap: () {
              Navigator.pushNamed(context, '/transactions');
            },
          ),
        ],
      ),
    );
  }
}

class _ActionButton extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;
  final VoidCallback onTap;

  const _ActionButton({
    required this.icon,
    required this.label,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: color.withOpacity(0.1),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(
            color: color.withOpacity(0.3),
            width: 1,
          ),
        ),
        child: Column(
          children: [
            Icon(icon, color: color, size: 32),
            const SizedBox(height: 8),
            Text(
              label,
              style: TextStyle(
                color: color,
                fontSize: 12,
                fontWeight: FontWeight.w500,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

