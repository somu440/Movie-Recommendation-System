import React, { useState } from 'react';
import axios from 'axios';
import { Button } from "@/components/ui/button";
import { CreditCard, Smartphone, Building, Wallet } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const RAZORPAY_KEY_ID = process.env.REACT_APP_RAZORPAY_KEY_ID;

const PaymentButton = ({ 
  amount, 
  propertyId, 
  ownerId, 
  transactionType, 
  onSuccess, 
  onError,
  disabled = false,
  children,
  variant = "default",
  size = "default",
  className = ""
}) => {
  const [loading, setLoading] = useState(false);

  const formatCurrency = (amount) => {
    // Format in Indian Rupees (INR)
    if (amount >= 10000000) { // 1 Cr and above
      return `₹${(amount / 10000000).toFixed(1)} Cr`;
    } else if (amount >= 100000) { // 1 Lakh and above
      return `₹${(amount / 100000).toFixed(1)} L`;
    } else {
      return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0,
      }).format(amount);
    }
  };

  const loadRazorpayScript = () => {
    return new Promise((resolve) => {
      const script = document.createElement('script');
      script.src = 'https://checkout.razorpay.com/v1/checkout.js';
      script.onload = () => resolve(true);
      script.onerror = () => resolve(false);
      document.body.appendChild(script);
    });
  };

  const handlePayment = async () => {
    setLoading(true);
    
    try {
      // For demo purposes, simulate the payment process
      if (RAZORPAY_KEY_ID.includes('test_1234567890123456')) {
        // Demo mode - simulate successful payment after 2 seconds
        await new Promise(resolve => setTimeout(resolve, 2000));
        
        const demoPaymentDetails = {
          paymentId: `pay_demo_${Date.now()}`,
          orderId: `order_demo_${Date.now()}`,
          amount: amount,
          transactionType: transactionType
        };
        
        onSuccess && onSuccess(demoPaymentDetails);
        setLoading(false);
        return;
      }

      // Production mode - actual Razorpay integration
      // Load Razorpay script
      const isScriptLoaded = await loadRazorpayScript();
      if (!isScriptLoaded) {
        throw new Error('Razorpay script failed to load');
      }

      // Create payment order
      const orderResponse = await axios.post(`${BACKEND_URL}/api/payments/create-order`, {
        property_id: propertyId,
        owner_id: ownerId,
        transaction_type: transactionType,
        amount: amount,
        metadata: {
          timestamp: new Date().toISOString(),
          source: 'web_app'
        }
      });

      const { razorpay_order_id, key, metadata } = orderResponse.data;

      // Razorpay payment options
      const options = {
        key: key || RAZORPAY_KEY_ID,
        amount: amount * 100, // Amount in paise
        currency: 'INR',
        name: 'Elite Vacation Homes',
        description: getTransactionDescription(transactionType, metadata),
        order_id: razorpay_order_id,
        handler: async (response) => {
          try {
            // Verify payment
            const verifyResponse = await axios.post(`${BACKEND_URL}/api/payments/verify`, {
              razorpay_order_id: response.razorpay_order_id,
              razorpay_payment_id: response.razorpay_payment_id,
              razorpay_signature: response.razorpay_signature
            });

            if (verifyResponse.data.success) {
              onSuccess && onSuccess({
                paymentId: response.razorpay_payment_id,
                orderId: response.razorpay_order_id,
                amount: amount,
                transactionType: transactionType
              });
            } else {
              throw new Error('Payment verification failed');
            }
          } catch (error) {
            console.error('Payment verification error:', error);
            onError && onError(error.response?.data?.detail || 'Payment verification failed');
          }
        },
        prefill: {
          name: getOwnerName(ownerId),
          email: `${ownerId}@elitevacationhomes.com`,
          contact: '9000000000'
        },
        notes: {
          property_id: propertyId,
          owner_id: ownerId,
          transaction_type: transactionType
        },
        theme: {
          color: '#f59e0b' // Amber color matching the app theme
        },
        modal: {
          ondismiss: () => {
            setLoading(false);
          }
        }
      };

      // Open Razorpay checkout
      const razorpay = new window.Razorpay(options);
      razorpay.open();

    } catch (error) {
      console.error('Payment error:', error);
      onError && onError(error.response?.data?.detail || 'Payment failed to initialize');
    } finally {
      setLoading(false);
    }
  };

  const getTransactionDescription = (type, metadata) => {
    switch (type) {
      case 'property_purchase':
        return `Property Share Purchase - ${metadata?.property_id}`;
      case 'maintenance_fee':
        return 'Annual Maintenance Fee';
      case 'booking_deposit':
        return 'Property Booking Deposit';
      default:
        return 'Elite Vacation Homes Payment';
    }
  };

  const getOwnerName = (ownerId) => {
    const ownerNames = {
      'owner_priya': 'Priya Sharma',
      'owner_rahul': 'Rahul Mehta',
      'owner_anjali': 'Anjali Patel',
      'owner_vikram': 'Vikram Singh',
      'owner_kavya': 'Kavya Reddy',
      'owner_aditya': 'Aditya Nair',
      'owner_divya': 'Divya Menon',
      'owner_sameer': 'Sameer Pillai',
      'owner_arjun': 'Arjun Khanna',
      'owner_shreya': 'Shreya Agarwal',
      'owner_karan': 'Karan Malhotra',
      'owner_meera': 'Meera Joshi'
    };
    return ownerNames[ownerId] || 'Property Owner';
  };

  const getPaymentIcon = () => {
    switch (transactionType) {
      case 'property_purchase':
        return <Building className="w-4 h-4 mr-2" />;
      case 'maintenance_fee':
        return <Wallet className="w-4 h-4 mr-2" />;
      case 'booking_deposit':
        return <CreditCard className="w-4 h-4 mr-2" />;
      default:
        return <Smartphone className="w-4 h-4 mr-2" />;
    }
  };

  const isDemo = RAZORPAY_KEY_ID.includes('test_1234567890123456');

  return (
    <Button
      onClick={handlePayment}
      disabled={disabled || loading}
      variant={variant}
      size={size}
      className={`${className} ${loading ? 'opacity-50 cursor-not-allowed' : ''}`}
      data-testid={`payment-btn-${transactionType}`}
    >
      {loading ? (
        <>
          <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2"></div>
          {isDemo ? 'Demo Processing...' : 'Processing...'}
        </>
      ) : (
        <>
          {getPaymentIcon()}
          {children || `${isDemo ? 'Demo: ' : ''}Pay ${formatCurrency(amount)}`}
        </>
      )}
    </Button>
  );
};

export default PaymentButton;