import 'package:flutter/material.dart';
import 'package:wallet_app/utils/theme.dart';
import 'package:wallet_app/widgets/balance_card.dart';
import 'package:wallet_app/widgets/action_buttons.dart';
import 'package:wallet_app/widgets/transaction_list.dart';

class DashboardScreen extends StatelessWidget {
  const DashboardScreen({super.key});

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
          child: Column(
            children: [
              // App Bar
              Padding(
                padding: const EdgeInsets.all(16.0),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    const Text(
                      'Biometric Wallet',
                      style: TextStyle(
                        fontSize: 24,
                        fontWeight: FontWeight.bold,
                        color: AppTheme.textPrimary,
                      ),
                    ),
                    IconButton(
                      icon: const Icon(Icons.person, color: AppTheme.neonBlue),
                      onPressed: () {
                        Navigator.pushNamed(context, '/profile');
                      },
                    ),
                  ],
                ),
              ),
              
              // Balance Card
              const Padding(
                padding: EdgeInsets.symmetric(horizontal: 16.0),
                child: BalanceCard(),
              ),
              
              const SizedBox(height: 24),
              
              // Action Buttons
              const ActionButtons(),
              
              const SizedBox(height: 24),
              
              // Recent Transactions
              Expanded(
                child: Container(
                  margin: const EdgeInsets.all(16),
                  decoration: AppTheme.glassCard,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Padding(
                        padding: const EdgeInsets.all(16.0),
                        child: Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            const Text(
                              'Recent Transactions',
                              style: TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.w600,
                                color: AppTheme.textPrimary,
                              ),
                            ),
                            TextButton(
                              onPressed: () {
                                Navigator.pushNamed(context, '/transactions');
                              },
                              child: const Text(
                                'View All',
                                style: TextStyle(color: AppTheme.neonBlue),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const Expanded(child: TransactionList()),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

