import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { CreditCard, Smartphone, Building, Wallet, CheckCircle } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const PaymentMethods = () => {
  const [paymentMethods, setPaymentMethods] = useState([]);
  const [supportedBanks, setSupportedBanks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPaymentMethods();
  }, []);

  const loadPaymentMethods = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/payments/methods`);
      setPaymentMethods(response.data.methods);
      setSupportedBanks(response.data.supported_banks);
    } catch (error) {
      console.error('Error loading payment methods:', error);
    } finally {
      setLoading(false);
    }
  };

  const getMethodIcon = (type) => {
    switch (type) {
      case 'upi':
        return <Smartphone className="w-8 h-8 text-blue-600" />;
      case 'card':
        return <CreditCard className="w-8 h-8 text-purple-600" />;
      case 'netbanking':
        return <Building className="w-8 h-8 text-green-600" />;
      case 'wallet':
        return <Wallet className="w-8 h-8 text-orange-600" />;
      default:
        return <CheckCircle className="w-8 h-8 text-gray-600" />;
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-8">
        <div className="w-8 h-8 border-4 border-amber-600 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Payment Methods */}
      <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
        <CardHeader>
          <CardTitle className="flex items-center">
            <CreditCard className="w-5 h-5 mr-2 text-amber-600" />
            Secure Payment Options
          </CardTitle>
          <p className="text-sm text-gray-600">
            Multiple payment methods supported for your convenience
          </p>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-2 gap-4">
            {paymentMethods.map((method, index) => (
              <Card key={index} className="p-4 border border-gray-200 hover:shadow-lg transition-shadow">
                <div className="flex items-start space-x-4">
                  {getMethodIcon(method.type)}
                  <div className="flex-1">
                    <h4 className="font-semibold text-gray-900">{method.name}</h4>
                    <p className="text-sm text-gray-600 mt-1">{method.description}</p>
                    <Badge className="mt-2 bg-green-100 text-green-800">
                      <CheckCircle className="w-3 h-3 mr-1" />
                      Available
                    </Badge>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Supported Banks */}
      <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
        <CardHeader>
          <CardTitle className="flex items-center">
            <Building className="w-5 h-5 mr-2 text-green-600" />
            Supported Banks
          </CardTitle>
          <p className="text-sm text-gray-600">
            All major Indian banks supported for Net Banking
          </p>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
            {supportedBanks.slice(0, 8).map((bank, index) => (
              <Badge
                key={index}
                variant="outline"
                className="p-2 justify-center text-center text-xs hover:bg-gray-50"
              >
                {bank}
              </Badge>
            ))}
            {supportedBanks.length > 8 && (
              <Badge
                variant="outline"
                className="p-2 justify-center text-center text-xs bg-gray-50 text-gray-500"
              >
                +{supportedBanks.length - 8} more
              </Badge>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Security Information */}
      <Card className="shadow-xl border-0 bg-green-50/80 backdrop-blur-md border-green-200">
        <CardContent className="p-6">
          <div className="flex items-start space-x-4">
            <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center">
              <CheckCircle className="w-6 h-6 text-green-600" />
            </div>
            <div>
              <h4 className="font-semibold text-green-900">Secure & Encrypted</h4>
              <p className="text-sm text-green-700 mt-1">
                All transactions are protected with bank-level security. 
                Your payment details are encrypted and never stored on our servers.
              </p>
              <div className="flex flex-wrap gap-2 mt-3">
                <Badge className="bg-green-100 text-green-800 text-xs">256-bit SSL</Badge>
                <Badge className="bg-green-100 text-green-800 text-xs">PCI DSS Certified</Badge>
                <Badge className="bg-green-100 text-green-800 text-xs">RBI Compliant</Badge>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default PaymentMethods;