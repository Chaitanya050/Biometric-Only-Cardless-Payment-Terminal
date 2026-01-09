package com.biometric.pos.ui.payment

import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import androidx.fragment.app.Fragment
import androidx.navigation.fragment.findNavController
import com.biometric.pos.databinding.FragmentPaymentModeBinding

class PaymentModeFragment : Fragment() {

    private var _binding: FragmentPaymentModeBinding? = null
    private val binding get() = _binding!!

    override fun onCreateView(
        inflater: LayoutInflater,
        container: ViewGroup?,
        savedInstanceState: Bundle?
    ): View {
        _binding = FragmentPaymentModeBinding.inflate(inflater, container, false)
        return binding.root
    }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)

        binding.btnFaceScan.setOnClickListener {
            findNavController().navigate(R.id.action_paymentModeFragment_to_faceScanFragment)
        }

        binding.btnUpi.setOnClickListener {
            // Navigate to UPI QR
            // findNavController().navigate(R.id.action_paymentModeFragment_to_upiFragment)
        }

        binding.btnCard.setOnClickListener {
            // Navigate to Card payment
            // findNavController().navigate(R.id.action_paymentModeFragment_to_cardFragment)
        }

        binding.btnNetbanking.setOnClickListener {
            // Navigate to NetBanking
            // findNavController().navigate(R.id.action_paymentModeFragment_to_netbankingFragment)
        }

        binding.btnPalmVein.setOnClickListener {
            // Navigate to Palm Vein (stubbed)
            // findNavController().navigate(R.id.action_paymentModeFragment_to_palmVeinFragment)
        }
    }

    override fun onDestroyView() {
        super.onDestroyView()
        _binding = null
    }
}

