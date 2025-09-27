import React, { useState, useEffect } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import axios from "axios";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Calendar } from "@/components/ui/calendar";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Progress } from "@/components/ui/progress";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { CalendarDays, Users, Home, BarChart3, Sparkles, Trophy, Clock, TrendingUp, ArrowLeft, Building, Mountain, Building2, Waves, RefreshCw, MessageCircle, CheckCircle, XCircle, Activity, AlertTriangle, Thermometer, Droplets, Zap, Wind, DollarSign, PieChart, Briefcase, CreditCard } from "lucide-react";
import PaymentButton from "@/components/payments/PaymentButton";
import PaymentMethods from "@/components/payments/PaymentMethods";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const PropertyTypeIcon = ({ type, className = "w-5 h-5" }) => {
  const icons = {
    oceanfront_villa: <Waves className={className} />,
    mountain_cabin: <Mountain className={className} />,
    city_penthouse: <Building2 className={className} />,
    beachfront_house: <Waves className={className} />
  };
  return icons[type] || <Home className={className} />;
};

const LandingPage = () => {
  const [showDashboard, setShowDashboard] = useState(false);
  const [selectedPropertyId, setSelectedPropertyId] = useState(null);
  const [properties, setProperties] = useState([]);
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    loadPropertiesAndStats();
  }, []);

  const loadPropertiesAndStats = async () => {
    try {
      const [propertiesResponse, statsResponse] = await Promise.all([
        axios.get(`${API}/properties`),
        axios.get(`${API}/stats`)
      ]);
      setProperties(propertiesResponse.data);
      setStats(statsResponse.data);
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePropertySelect = (propertyId) => {
    setSelectedPropertyId(propertyId);
    setShowDashboard(true);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-amber-50 via-cream-100 to-warm-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-amber-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-lg text-gray-600">Loading Elite Properties...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 via-cream-100 to-warm-gray-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-md border-b border-amber-200/30 sticky top-0 z-50">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-r from-amber-600 to-orange-600 rounded-xl flex items-center justify-center">
                <Home className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-amber-800 to-orange-700 bg-clip-text text-transparent">
                  Elite Vacation Homes
                </h1>
                {stats && (
                  <p className="text-xs text-gray-500">
                    {stats.total_properties} Properties • {stats.total_owners} Co-Owners
                  </p>
                )}
              </div>
            </div>
            <Button 
              onClick={() => setShowDashboard(true)}
              className="bg-gradient-to-r from-amber-600 to-orange-600 hover:from-amber-700 hover:to-orange-700 text-white px-6 py-2 rounded-full font-medium transition-all duration-300 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
              data-testid="browse-properties-btn"
            >
              Browse Properties
            </Button>
          </div>
        </div>
      </header>

      {!showDashboard ? (
        <div>
          {/* Hero Section */}
          <section className="py-20 px-6">
            <div className="container mx-auto text-center">
              <div className="max-w-4xl mx-auto">
                <Badge className="mb-6 bg-amber-100 text-amber-800 px-4 py-2 text-sm font-medium rounded-full border border-amber-200">
                  🏆 Fractional Luxury Ownership Platform
                </Badge>
                <h1 className="text-6xl lg:text-7xl font-bold text-gray-900 mb-8 leading-tight">
                  Own Your Dream
                  <span className="block bg-gradient-to-r from-amber-600 to-orange-600 bg-clip-text text-transparent">
                    Vacation Homes
                  </span>
                </h1>
                <p className="text-xl text-gray-600 mb-12 max-w-3xl mx-auto leading-relaxed">
                  Skip the hassle and cost of full ownership. Get 1/8 to 1/2 shares in luxury vacation homes 
                  with our AI-powered SmartStay™ scheduling that ensures fair, optimized usage for all co-owners.
                </p>
                <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
                  <Button 
                    size="lg" 
                    onClick={() => setShowDashboard(true)}
                    className="bg-gradient-to-r from-amber-600 to-orange-600 hover:from-amber-700 hover:to-orange-700 text-white px-8 py-4 text-lg rounded-full font-semibold transition-all duration-300 shadow-xl hover:shadow-2xl transform hover:-translate-y-1"
                    data-testid="get-started-btn"
                  >
                    <Sparkles className="w-5 h-5 mr-2" />
                    Explore Portfolio
                  </Button>
                  <Button 
                    variant="outline" 
                    size="lg"
                    className="border-2 border-amber-600 text-amber-700 hover:bg-amber-50 px-8 py-4 text-lg rounded-full font-semibold transition-all duration-300"
                    data-testid="learn-more-btn"
                  >
                    Learn More
                  </Button>
                </div>
              </div>
            </div>
          </section>

          {/* Properties Portfolio */}
          <section className="py-16 px-6 bg-white/40 backdrop-blur-sm">
            <div className="container mx-auto">
              <div className="text-center mb-12">
                <h2 className="text-4xl font-bold text-gray-900 mb-4">Luxury Properties Portfolio</h2>
                <p className="text-lg text-gray-600">Discover premium vacation homes across stunning destinations</p>
              </div>
              
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8 max-w-7xl mx-auto">
                {properties.slice(0, 3).map((property) => (
                  <Card key={property.id} className="overflow-hidden shadow-xl border-0 bg-white/90 backdrop-blur-md hover:shadow-2xl transition-all duration-300 hover:-translate-y-2 cursor-pointer group">
                    <div className="relative h-48">
                      <img 
                        src={property.image_url}
                        alt={property.name}
                        className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
                      />
                      <div className="absolute top-4 left-4">
                        <Badge className="bg-emerald-600 text-white px-3 py-1 flex items-center space-x-1">
                          <PropertyTypeIcon type={property.property_type} className="w-3 h-3" />
                          <span>{property.owners.length} Co-Owners</span>
                        </Badge>
                      </div>
                      <div className="absolute top-4 right-4">
                        <Badge className="bg-white/90 text-gray-800 px-3 py-1">
                          Available Shares
                        </Badge>
                      </div>
                    </div>
                    <CardContent className="p-6">
                      <h3 className="text-xl font-bold text-gray-900 mb-2">{property.name}</h3>
                      <p className="text-amber-700 mb-3 font-medium">📍 {property.location}</p>
                      <p className="text-gray-600 text-sm mb-4 leading-relaxed line-clamp-2">
                        {property.description}
                      </p>
                      
                      <div className="flex flex-wrap gap-2 mb-4">
                        {property.amenities.slice(0, 3).map((amenity, index) => (
                          <Badge key={index} variant="outline" className="text-xs">
                            {amenity}
                          </Badge>
                        ))}
                        {property.amenities.length > 3 && (
                          <Badge variant="outline" className="text-xs">
                            +{property.amenities.length - 3} more
                          </Badge>
                        )}
                      </div>
                      
                      <Button 
                        onClick={() => handlePropertySelect(property.id)}
                        className="w-full bg-gradient-to-r from-amber-600 to-orange-600 hover:from-amber-700 hover:to-orange-700 text-white py-2 rounded-xl font-semibold transition-all duration-300"
                        data-testid={`view-property-${property.id}`}
                      >
                        <CalendarDays className="w-4 h-4 mr-2" />
                        View Smart Schedule
                      </Button>
                    </CardContent>
                  </Card>
                ))}
              </div>
              
              {properties.length > 3 && (
                <div className="text-center mt-8">
                  <Button 
                    onClick={() => setShowDashboard(true)}
                    variant="outline"
                    size="lg"
                    className="border-2 border-amber-600 text-amber-700 hover:bg-amber-50 px-8 py-3 rounded-full font-semibold"
                    data-testid="view-all-properties-btn"
                  >
                    View All {properties.length} Properties
                  </Button>
                </div>
              )}
            </div>
          </section>

          {/* AI Features */}
          <section className="py-20 px-6">
            <div className="container mx-auto">
              <div className="text-center mb-16">
                <h2 className="text-4xl font-bold text-gray-900 mb-4">Powered by AI Innovation</h2>
                <p className="text-lg text-gray-600 max-w-2xl mx-auto">
                  Our proprietary SmartStay™ algorithm eliminates scheduling conflicts and ensures fair usage distribution across all properties
                </p>
              </div>
              
              <div className="grid md:grid-cols-3 gap-8 max-w-6xl mx-auto">
                <Card className="p-8 text-center shadow-xl border-0 bg-white/90 backdrop-blur-md hover:shadow-2xl transition-all duration-300 hover:-translate-y-1">
                  <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-indigo-600 rounded-2xl flex items-center justify-center mx-auto mb-6">
                    <BarChart3 className="w-8 h-8 text-white" />
                  </div>
                  <h3 className="text-xl font-bold text-gray-900 mb-4">Smart Pricing</h3>
                  <p className="text-gray-600 leading-relaxed">
                    ML models analyze market data and co-ownership variables for optimal fractional share pricing across properties
                  </p>
                </Card>
                
                <Card className="p-8 text-center shadow-xl border-0 bg-white/90 backdrop-blur-md hover:shadow-2xl transition-all duration-300 hover:-translate-y-1">
                  <div className="w-16 h-16 bg-gradient-to-r from-emerald-500 to-teal-600 rounded-2xl flex items-center justify-center mx-auto mb-6">
                    <CalendarDays className="w-8 h-8 text-white" />
                  </div>
                  <h3 className="text-xl font-bold text-gray-900 mb-4">SmartStay™ Scheduling</h3>
                  <p className="text-gray-600 leading-relaxed">
                    Proprietary algorithms ensure equitable scheduling among co-owners, fairly distributing peak seasons across all properties
                  </p>
                </Card>
                
                <Card className="p-8 text-center shadow-xl border-0 bg-white/90 backdrop-blur-md hover:shadow-2xl transition-all duration-300 hover:-translate-y-1">
                  <div className="w-16 h-16 bg-gradient-to-r from-orange-500 to-red-600 rounded-2xl flex items-center justify-center mx-auto mb-6">
                    <TrendingUp className="w-8 h-8 text-white" />
                  </div>
                  <h3 className="text-xl font-bold text-gray-900 mb-4">Predictive Maintenance</h3>
                  <p className="text-gray-600 leading-relaxed">
                    IoT integration predicts system failures before they occur across the entire portfolio, ensuring seamless experiences
                  </p>
                </Card>
              </div>
            </div>
          </section>
        </div>
      ) : (
        <PropertyDashboard 
          properties={properties} 
          selectedPropertyId={selectedPropertyId}
          onBack={() => setShowDashboard(false)}
          onPropertySelect={setSelectedPropertyId}
        />
      )}
    </div>
  );
};

const InvestmentDashboard = ({ property, currentPropertyId }) => {
  const [portfolioData, setPortfolioData] = useState(null);
  const [marketData, setMarketData] = useState([]);
  const [selectedOwner, setSelectedOwner] = useState("owner_sarah");
  const [ownerPerformance, setOwnerPerformance] = useState(null);
  const [shareValuation, setShareValuation] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (currentPropertyId) {
      loadInvestmentData();
    }
  }, [currentPropertyId, selectedOwner]);

  const loadInvestmentData = async () => {
    try {
      setLoading(true);
      
      // Load portfolio overview
      const portfolioResponse = await axios.get(`${API}/investment/${currentPropertyId}/portfolio`);
      setPortfolioData(portfolioResponse.data);

      // Load market data
      const marketResponse = await axios.get(`${API}/pricing/market-data`);
      setMarketData(marketResponse.data);

      // Load owner performance
      if (selectedOwner) {
        const performanceResponse = await axios.get(`${API}/investment/${currentPropertyId}/owners/${selectedOwner}/performance`);
        setOwnerPerformance(performanceResponse.data);

        // Load share valuation
        const owner = property?.owners.find(o => o.id === selectedOwner);
        if (owner) {
          const valuationResponse = await axios.post(`${API}/pricing/calculate`, {
            property_id: currentPropertyId,
            ownership_share: owner.ownership_share
          });
          setShareValuation(valuationResponse.data);
        }
      }
      
    } catch (error) {
      console.error('Error loading investment data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (risk) => {
    switch (risk) {
      case 'low': return 'text-green-600 bg-green-100';
      case 'medium': return 'text-yellow-600 bg-yellow-100';
      case 'high': return 'text-red-600 bg-red-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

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

  const formatPercentage = (value) => {
    return `${value >= 0 ? '+' : ''}${value.toFixed(1)}%`;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="w-8 h-8 border-4 border-amber-600 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Portfolio Overview */}
      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600">Total Portfolio Value</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-emerald-600" data-testid="portfolio-value">
              {portfolioData ? formatCurrency(portfolioData.total_current_value) : '$0'}
            </div>
            <p className="text-xs text-gray-500 mt-1">
              Market Value: {portfolioData ? formatCurrency(portfolioData.total_property_value) : '$0'}
            </p>
          </CardContent>
        </Card>

        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600">Total Invested</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-blue-600" data-testid="total-invested">
              {portfolioData ? formatCurrency(portfolioData.total_invested) : '$0'}
            </div>
            <p className="text-xs text-gray-500 mt-1">
              {portfolioData?.owner_count || 0} Co-Owners
            </p>
          </CardContent>
        </Card>

        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600">Portfolio ROI</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-green-600" data-testid="portfolio-roi">
              {portfolioData ? formatPercentage(portfolioData.portfolio_roi) : '0%'}
            </div>
            <p className="text-xs text-gray-500 mt-1">Annual Return</p>
          </CardContent>
        </Card>

        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600">Market Trend</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center space-x-2">
              <TrendingUp className="w-8 h-8 text-green-500" />
              <div>
                <div className="text-2xl font-bold text-green-600">Rising</div>
                <p className="text-xs text-gray-500">8.5% Appreciation</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-8">
        {/* Owner Performance */}
        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Briefcase className="w-5 h-5 mr-2 text-blue-600" />
              Owner Investment Performance
            </CardTitle>
            <Select value={selectedOwner} onValueChange={setSelectedOwner}>
              <SelectTrigger className="w-64" data-testid="owner-selector">
                <SelectValue placeholder="Select owner" />
              </SelectTrigger>
              <SelectContent>
                {property?.owners.map((owner) => (
                  <SelectItem key={owner.id} value={owner.id}>
                    {owner.name} ({owner.ownership_share})
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </CardHeader>
          <CardContent>
            {ownerPerformance ? (
              <div className="space-y-6">
                {/* Investment Summary */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="text-center p-4 bg-blue-50 rounded-lg">
                    <div className="text-2xl font-bold text-blue-700">
                      {formatCurrency(ownerPerformance.initial_investment)}
                    </div>
                    <div className="text-sm text-gray-600">Initial Investment</div>
                  </div>
                  <div className="text-center p-4 bg-green-50 rounded-lg">
                    <div className="text-2xl font-bold text-green-700">
                      {formatCurrency(ownerPerformance.current_value)}
                    </div>
                    <div className="text-sm text-gray-600">Current Value</div>
                  </div>
                </div>

                {/* Performance Metrics */}
                <div className="space-y-4">
                  <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                    <span className="font-medium text-gray-900">Total Return</span>
                    <span className={`font-bold ${ownerPerformance.total_return >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {formatCurrency(ownerPerformance.total_return)}
                    </span>
                  </div>
                  <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                    <span className="font-medium text-gray-900">Annual ROI</span>
                    <span className={`font-bold ${ownerPerformance.annual_roi >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {formatPercentage(ownerPerformance.annual_roi)}
                    </span>
                  </div>
                  <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                    <span className="font-medium text-gray-900">Market Appreciation</span>
                    <span className="font-bold text-blue-600">
                      {formatPercentage(ownerPerformance.market_appreciation)}
                    </span>
                  </div>
                  <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                    <span className="font-medium text-gray-900">Days Used YTD</span>
                    <span className="font-bold text-gray-900">
                      {ownerPerformance.days_used_ytd} days
                    </span>
                  </div>
                  <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                    <span className="font-medium text-gray-900">Cost per Day</span>
                    <span className="font-bold text-gray-900">
                      {formatCurrency(ownerPerformance.cost_per_day_actual)}
                    </span>
                  </div>
                  <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                    <span className="font-medium text-gray-900">Rental Income Potential</span>
                    <span className="font-bold text-green-600">
                      {formatCurrency(ownerPerformance.rental_income_potential)}
                    </span>
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center py-8">
                <PieChart className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500">Select an owner to view performance</p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Smart Pricing Valuation */}
        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader>
            <CardTitle className="flex items-center">
              <DollarSign className="w-5 h-5 mr-2 text-green-600" />
              Smart Pricing Valuation
            </CardTitle>
            <p className="text-sm text-gray-600">AI-powered market analysis</p>
          </CardHeader>
          <CardContent>
            {shareValuation ? (
              <div className="space-y-6">
                {/* Current Valuation */}
                <div className="text-center p-6 bg-gradient-to-r from-green-50 to-emerald-50 rounded-xl border border-green-200">
                  <div className="text-3xl font-bold text-green-700 mb-2">
                    {formatCurrency(shareValuation.recommended_price)}
                  </div>
                  <div className="text-sm text-gray-600 mb-1">Recommended Share Price</div>
                  <div className="text-xs text-gray-500">
                    Market Value: {formatCurrency(shareValuation.current_market_value)}
                  </div>
                </div>

                {/* Pricing Breakdown */}
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-gray-600">Price per Day</span>
                    <span className="font-bold text-gray-900">
                      {formatCurrency(shareValuation.price_per_day)}
                    </span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-gray-600">Expected Annual ROI</span>
                    <span className="font-bold text-green-600">
                      {formatPercentage(shareValuation.annual_roi_estimate)}
                    </span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-gray-600">Investment Risk</span>
                    <Badge className={`capitalize ${getRiskColor(shareValuation.investment_risk)}`}>
                      {shareValuation.investment_risk}
                    </Badge>
                  </div>
                </div>

                {/* Market Factors */}
                <div>
                  <h4 className="text-sm font-semibold text-gray-900 mb-3">Market Factors</h4>
                  <div className="space-y-2">
                    {Object.entries(shareValuation.market_factors).map(([factor, value]) => (
                      <div key={factor} className="flex justify-between items-center">
                        <span className="text-xs text-gray-600 capitalize">
                          {factor.replace('_', ' ')}
                        </span>
                        <div className="flex items-center">
                          <div className="w-16 bg-gray-200 rounded-full h-2 mr-2">
                            <div 
                              className="bg-blue-600 h-2 rounded-full" 
                              style={{width: `${Math.min(value * 100, 100)}%`}}
                            ></div>
                          </div>
                          <span className="text-xs font-medium text-gray-900">
                            {(value * 100).toFixed(0)}%
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center py-8">
                <DollarSign className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500">Loading pricing analysis...</p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Market Data */}
      <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
        <CardHeader>
          <CardTitle className="flex items-center">
            <TrendingUp className="w-5 h-5 mr-2 text-purple-600" />
            Market Intelligence
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-3 gap-6">
            {marketData.map((market, index) => (
              <Card key={index} className="p-4 border border-gray-200">
                <div className="flex items-center justify-between mb-3">
                  <h4 className="font-semibold text-gray-900">{market.location}</h4>
                  <Badge className={`capitalize ${
                    market.market_trend === 'rising' ? 'bg-green-100 text-green-800' :
                    market.market_trend === 'stable' ? 'bg-blue-100 text-blue-800' :
                    'bg-red-100 text-red-800'
                  }`}>
                    {market.market_trend}
                  </Badge>
                </div>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-xs text-gray-600">Avg Property Value</span>
                    <span className="text-xs font-medium">
                      {formatCurrency(market.avg_property_value)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-xs text-gray-600">Daily Rental Rate</span>
                    <span className="text-xs font-medium">
                      {formatCurrency(market.avg_rental_rate_daily)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-xs text-gray-600">Annual Appreciation</span>
                    <span className="text-xs font-medium text-green-600">
                      +{market.appreciation_rate_annual}%
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-xs text-gray-600">Tourism Index</span>
                    <span className="text-xs font-medium">
                      {market.tourism_index}/100
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-xs text-gray-600">Demand Score</span>
                    <span className="text-xs font-medium">
                      {market.demand_score}/100
                    </span>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

const IoTDashboard = ({ property, currentPropertyId }) => {
  const [propertyHealth, setPropertyHealth] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [sensorReadings, setSensorReadings] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (currentPropertyId) {
      loadIoTData();
    }
  }, [currentPropertyId]);

  const loadIoTData = async () => {
    try {
      setLoading(true);
      
      // Load property health status
      const healthResponse = await axios.get(`${API}/properties/${currentPropertyId}/health`);
      setPropertyHealth(healthResponse.data);

      // Load maintenance alerts
      const alertsResponse = await axios.get(`${API}/properties/${currentPropertyId}/maintenance/alerts`);
      setAlerts(alertsResponse.data);

      // Load recent sensor readings
      const readingsResponse = await axios.get(`${API}/properties/${currentPropertyId}/sensors/readings?hours=24`);
      setSensorReadings(readingsResponse.data);
      
    } catch (error) {
      console.error('Error loading IoT data:', error);
    } finally {
      setLoading(false);
    }
  };

  const generateMockData = async () => {
    try {
      await axios.post(`${API}/properties/${currentPropertyId}/sensors/generate-mock-data`);
      // Reload data after generating
      loadIoTData();
    } catch (error) {
      console.error('Error generating mock data:', error);
    }
  };

  const acknowledgeAlert = async (alertId) => {
    try {
      await axios.put(`${API}/maintenance/alerts/${alertId}/acknowledge`);
      loadIoTData(); // Reload to show updated status
    } catch (error) {
      console.error('Error acknowledging alert:', error);
    }
  };

  const resolveAlert = async (alertId) => {
    try {
      await axios.put(`${API}/maintenance/alerts/${alertId}/resolve`);
      loadIoTData(); // Reload to show updated status
    } catch (error) {
      console.error('Error resolving alert:', error);
    }
  };

  const getSystemStatusIcon = (status) => {
    switch (status) {
      case 'alert': return <AlertTriangle className="w-5 h-5 text-red-500" />;
      case 'warning': return <AlertTriangle className="w-5 h-5 text-yellow-500" />;
      default: return <CheckCircle className="w-5 h-5 text-green-500" />;
    }
  };

  const getSensorIcon = (sensorType) => {
    if (sensorType.includes('temperature')) return <Thermometer className="w-4 h-4" />;
    if (sensorType.includes('humidity')) return <Droplets className="w-4 h-4" />;
    if (sensorType.includes('energy')) return <Zap className="w-4 h-4" />;
    if (sensorType.includes('air_quality')) return <Wind className="w-4 h-4" />;
    return <Activity className="w-4 h-4" />;
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'critical': return 'bg-red-100 text-red-800 border-red-200';
      case 'high': return 'bg-orange-100 text-orange-800 border-orange-200';
      case 'medium': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      default: return 'bg-blue-100 text-blue-800 border-blue-200';
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="w-8 h-8 border-4 border-amber-600 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Property Health Overview */}
      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600">Overall Health</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center space-x-3">
              <div className="text-3xl font-bold text-emerald-600" data-testid="health-score">
                {propertyHealth ? Math.round(propertyHealth.overall_health_score) : 0}%
              </div>
              <div className="flex-1">
                <Progress 
                  value={propertyHealth ? propertyHealth.overall_health_score : 0} 
                  className="h-2"
                />
                <p className="text-xs text-gray-500 mt-1">Property Systems</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600">Active Alerts</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center space-x-3">
              <AlertTriangle className="w-8 h-8 text-orange-500" />
              <div>
                <div className="text-2xl font-bold text-gray-900" data-testid="active-alerts-count">
                  {propertyHealth ? propertyHealth.active_alerts_count : 0}
                </div>
                <p className="text-xs text-gray-500">Require Attention</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600">Energy Efficiency</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center space-x-3">
              <Zap className="w-8 h-8 text-green-500" />
              <div>
                <div className="text-2xl font-bold text-green-600" data-testid="energy-efficiency">
                  {propertyHealth ? Math.round(propertyHealth.energy_efficiency_score) : 0}%
                </div>
                <p className="text-xs text-gray-500">Efficiency Rating</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600">Maintenance Due</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center space-x-3">
              <Clock className="w-8 h-8 text-blue-500" />
              <div>
                <div className="text-2xl font-bold text-blue-600" data-testid="maintenance-due-count">
                  {propertyHealth ? propertyHealth.maintenance_items_due : 0}
                </div>
                <p className="text-xs text-gray-500">Items This Week</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-8">
        {/* System Status */}
        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Activity className="w-5 h-5 mr-2 text-blue-600" />
              System Status
            </CardTitle>
          </CardHeader>
          <CardContent>
            {propertyHealth?.system_status ? (
              <div className="space-y-4">
                {Object.entries(propertyHealth.system_status).map(([system, status]) => (
                  <div key={system} className="flex items-center justify-between p-3 rounded-lg bg-gray-50">
                    <div className="flex items-center space-x-3">
                      {getSystemStatusIcon(status)}
                      <span className="font-medium text-gray-900">{system}</span>
                    </div>
                    <Badge 
                      className={`capitalize ${
                        status === 'normal' ? 'bg-green-100 text-green-800' :
                        status === 'warning' ? 'bg-yellow-100 text-yellow-800' :
                        'bg-red-100 text-red-800'
                      }`}
                    >
                      {status}
                    </Badge>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <Activity className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500">No sensor data available</p>
                <Button 
                  onClick={generateMockData}
                  className="mt-4 bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 text-white"
                  data-testid="generate-iot-data-btn"
                >
                  Generate Demo Data
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Active Alerts */}
        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader>
            <CardTitle className="flex items-center">
              <AlertTriangle className="w-5 h-5 mr-2 text-orange-600" />
              Maintenance Alerts
            </CardTitle>
          </CardHeader>
          <CardContent>
            {alerts.length === 0 ? (
              <div className="text-center py-8">
                <CheckCircle className="w-12 h-12 text-green-500 mx-auto mb-4" />
                <p className="text-green-600 font-medium">All Systems Operating Normally</p>
                <p className="text-sm text-gray-500 mt-2">No maintenance alerts at this time</p>
              </div>
            ) : (
              <div className="space-y-4 max-h-64 overflow-y-auto">
                {alerts.map((alert) => (
                  <Card key={alert.id} className={`p-4 border ${getPriorityColor(alert.priority)}`}>
                    <div className="flex justify-between items-start">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-2">
                          <Badge className={`capitalize ${getPriorityColor(alert.priority)}`}>
                            {alert.priority}
                          </Badge>
                          <span className="text-xs text-gray-500">
                            {new Date(alert.created_at).toLocaleDateString()}
                          </span>
                        </div>
                        <h4 className="font-semibold text-gray-900">{alert.alert_type}</h4>
                        <p className="text-sm text-gray-600 mb-2">{alert.message}</p>
                        <p className="text-xs text-gray-500 italic">
                          Recommended: {alert.recommended_action}
                        </p>
                        {alert.estimated_cost && (
                          <p className="text-xs text-gray-500 mt-1">
                            Estimated Cost: ${Math.round(alert.estimated_cost)}
                          </p>
                        )}
                      </div>
                      <div className="flex flex-col space-y-2 ml-4">
                        {alert.status === 'active' && (
                          <>
                            <Button 
                              size="sm"
                              onClick={() => acknowledgeAlert(alert.id)}
                              className="bg-blue-500 hover:bg-blue-600 text-white text-xs px-2 py-1"
                              data-testid={`acknowledge-alert-${alert.id}`}
                            >
                              Acknowledge
                            </Button>
                            <Button 
                              size="sm"
                              onClick={() => resolveAlert(alert.id)}
                              className="bg-green-500 hover:bg-green-600 text-white text-xs px-2 py-1"
                              data-testid={`resolve-alert-${alert.id}`}
                            >
                              Resolve
                            </Button>
                          </>
                        )}
                        {alert.status === 'acknowledged' && (
                          <Badge className="bg-blue-100 text-blue-800">
                            Acknowledged
                          </Badge>
                        )}
                        {alert.status === 'resolved' && (
                          <Badge className="bg-green-100 text-green-800">
                            Resolved
                          </Badge>
                        )}
                      </div>
                    </div>
                  </Card>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Recent Sensor Readings */}
      {sensorReadings.length > 0 && (
        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Activity className="w-5 h-5 mr-2 text-green-600" />
              Recent Sensor Activity (Last 24 Hours)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {sensorReadings.slice(0, 6).map((reading) => (
                <Card key={reading.id} className="p-4 border border-gray-200">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center space-x-2">
                      {getSensorIcon(reading.sensor_type)}
                      <span className="text-sm font-medium text-gray-900 capitalize">
                        {reading.sensor_type.replace('_', ' ')}
                      </span>
                    </div>
                    <Badge className={reading.is_normal ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}>
                      {reading.is_normal ? 'Normal' : 'Alert'}
                    </Badge>
                  </div>
                  <div className="text-2xl font-bold text-gray-900 mb-1">
                    {reading.value} {reading.unit}
                  </div>
                  <p className="text-xs text-gray-500">{reading.sensor_location}</p>
                  <p className="text-xs text-gray-400">
                    {new Date(reading.timestamp).toLocaleTimeString()}
                  </p>
                </Card>
              ))}
            </div>
            {sensorReadings.length > 6 && (
              <p className="text-center text-sm text-gray-500 mt-4">
                +{sensorReadings.length - 6} more sensor readings available
              </p>
            )}
          </CardContent>
        </Card>
      )}

      {/* Predictive Insights */}
      {propertyHealth?.predicted_issues && propertyHealth.predicted_issues.length > 0 && (
        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader>
            <CardTitle className="flex items-center">
              <TrendingUp className="w-5 h-5 mr-2 text-purple-600" />
              Predictive Insights
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {propertyHealth.predicted_issues.map((issue, index) => (
                <div key={index} className="flex items-start space-x-3 p-3 rounded-lg bg-purple-50 border border-purple-200">
                  <TrendingUp className="w-5 h-5 text-purple-600 mt-0.5" />
                  <div>
                    <p className="text-sm font-medium text-purple-900">{issue}</p>
                    <p className="text-xs text-purple-600">Proactive maintenance recommended</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

const SwapsManager = ({ property, currentPropertyId, selectedYear }) => {
  const [availableDays, setAvailableDays] = useState([]);
  const [swapRequests, setSwapRequests] = useState({ incoming: [], outgoing: [] });
  const [loading, setLoading] = useState(false);
  const [selectedOwner] = useState("owner_sarah"); // Demo: simulate logged in owner

  useEffect(() => {
    if (currentPropertyId) {
      loadSwapData();
    }
  }, [currentPropertyId]);

  const loadSwapData = async () => {
    try {
      setLoading(true);
      
      // Load available days for swap
      const availableResponse = await axios.get(`${API}/properties/${currentPropertyId}/swaps/available`);
      setAvailableDays(availableResponse.data);

      // Load swap requests for current owner
      if (selectedOwner) {
        const requestsResponse = await axios.get(
          `${API}/properties/${currentPropertyId}/owners/${selectedOwner}/swap-requests`
        );
        setSwapRequests({
          incoming: requestsResponse.data.incoming_requests || [],
          outgoing: requestsResponse.data.outgoing_requests || []
        });
      }
      
    } catch (error) {
      console.error('Error loading swap data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleOfferDays = async () => {
    // Demo: offer some days
    try {
      const offerData = {
        property_id: currentPropertyId,
        dates: ["2025-08-15", "2025-08-16", "2025-08-17"],
        reason: "Work schedule change - offering peak summer days"
      };

      await axios.post(
        `${API}/properties/${currentPropertyId}/swaps/offer?owner_id=${selectedOwner}`,
        offerData
      );
      
      // Reload data
      loadSwapData();
    } catch (error) {
      console.error('Error offering days:', error);
    }
  };

  const handleRequestDays = async (offerId, dates) => {
    try {
      const requestData = {
        swap_offer_id: offerId,
        requested_dates: dates,
        message: "Would love to use these days for family time!"
      };

      await axios.post(
        `${API}/swaps/${offerId}/request?owner_id=${selectedOwner}`,
        requestData
      );
      
      // Reload data
      loadSwapData();
    } catch (error) {
      console.error('Error requesting days:', error);
    }
  };

  const handleApproveRequest = async (requestId, approve) => {
    try {
      const responseData = {
        approve: approve,
        message: approve ? "Happy to share these days!" : "Sorry, these days are no longer available."
      };

      await axios.put(
        `${API}/swap-requests/${requestId}/respond?owner_id=${selectedOwner}`,
        responseData
      );
      
      // Reload data
      loadSwapData();
    } catch (error) {
      console.error('Error responding to request:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="w-8 h-8 border-4 border-amber-600 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="grid lg:grid-cols-2 gap-8">
      {/* Available Days for Swap */}
      <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
        <CardHeader>
          <CardTitle className="flex items-center">
            <RefreshCw className="w-5 h-5 mr-2 text-emerald-600" />
            Available Days
          </CardTitle>
          <p className="text-sm text-gray-600">Days offered by other co-owners</p>
        </CardHeader>
        <CardContent>
          {availableDays.length === 0 ? (
            <div className="text-center py-8">
              <CalendarDays className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500">No days currently available for swap</p>
              <Button 
                onClick={handleOfferDays}
                className="mt-4 bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white"
                data-testid="demo-offer-days-btn"
              >
                Demo: Offer My Days
              </Button>
            </div>
          ) : (
            <div className="space-y-4">
              {availableDays.map((day, index) => (
                <Card key={index} className="p-4 border border-gray-200 hover:shadow-lg transition-shadow">
                  <div className="flex justify-between items-start">
                    <div>
                      <div className="flex items-center space-x-3 mb-2">
                        <div className="text-lg font-semibold text-gray-900">
                          {new Date(day.date).toLocaleDateString('en-US', { 
                            weekday: 'short',
                            month: 'short', 
                            day: 'numeric' 
                          })}
                        </div>
                        {day.is_peak_season && (
                          <Badge className="bg-yellow-100 text-yellow-800 px-2 py-1">
                            Peak Season
                          </Badge>
                        )}
                        {day.is_holiday && (
                          <Badge className="bg-red-100 text-red-800 px-2 py-1">
                            Holiday
                          </Badge>
                        )}
                      </div>
                      <p className="text-sm text-gray-600 mb-1">
                        Offered by <span className="font-medium">{day.offering_owner_name}</span>
                      </p>
                      {day.reason && (
                        <p className="text-xs text-gray-500 italic">{day.reason}</p>
                      )}
                    </div>
                    <Button 
                      size="sm"
                      onClick={() => handleRequestDays(day.offer_id, [day.date])}
                      className="bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600 text-white"
                      data-testid={`request-day-${day.date}`}
                    >
                      Request
                    </Button>
                  </div>
                </Card>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Swap Requests */}
      <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
        <CardHeader>
          <CardTitle className="flex items-center">
            <MessageCircle className="w-5 h-5 mr-2 text-blue-600" />
            Swap Requests
          </CardTitle>
          <p className="text-sm text-gray-600">Manage your swap requests</p>
        </CardHeader>
        <CardContent>
          <div className="space-y-6">
            {/* Incoming Requests */}
            {swapRequests.incoming.length > 0 && (
              <div>
                <h4 className="text-sm font-medium text-gray-900 mb-3">Incoming Requests</h4>
                <div className="space-y-3">
                  {swapRequests.incoming.map((item, index) => (
                    <Card key={index} className="p-4 border border-blue-200 bg-blue-50/50">
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <p className="font-medium text-gray-900">
                            {item.request.requesting_owner_name} wants your days:
                          </p>
                          <div className="flex flex-wrap gap-2 my-2">
                            {item.request.requested_dates.map(date => (
                              <Badge key={date} variant="outline" className="text-xs">
                                {new Date(date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                              </Badge>
                            ))}
                          </div>
                          {item.request.message && (
                            <p className="text-sm text-gray-600 italic">"{item.request.message}"</p>
                          )}
                          <p className="text-xs text-gray-500 mt-2">
                            Status: <span className="capitalize">{item.request.status}</span>
                          </p>
                        </div>
                        {item.request.status === 'pending' && (
                          <div className="flex space-x-2 ml-4">
                            <Button 
                              size="sm"
                              onClick={() => handleApproveRequest(item.request.id, true)}
                              className="bg-emerald-500 hover:bg-emerald-600 text-white"
                              data-testid={`approve-request-${item.request.id}`}
                            >
                              <CheckCircle className="w-4 h-4" />
                            </Button>
                            <Button 
                              size="sm"
                              variant="outline"
                              onClick={() => handleApproveRequest(item.request.id, false)}
                              className="border-red-300 text-red-600 hover:bg-red-50"
                              data-testid={`reject-request-${item.request.id}`}
                            >
                              <XCircle className="w-4 h-4" />
                            </Button>
                          </div>
                        )}
                      </div>
                    </Card>
                  ))}
                </div>
              </div>
            )}

            {/* Outgoing Requests */}
            {swapRequests.outgoing.length > 0 && (
              <div>
                <h4 className="text-sm font-medium text-gray-900 mb-3">Your Requests</h4>
                <div className="space-y-3">
                  {swapRequests.outgoing.map((item, index) => (
                    <Card key={index} className="p-4 border border-amber-200 bg-amber-50/50">
                      <div>
                        <p className="font-medium text-gray-900">
                          Request to {item.offer?.offering_owner_name}:
                        </p>
                        <div className="flex flex-wrap gap-2 my-2">
                          {item.request.requested_dates.map(date => (
                            <Badge key={date} variant="outline" className="text-xs">
                              {new Date(date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                            </Badge>
                          ))}
                        </div>
                        {item.request.message && (
                          <p className="text-sm text-gray-600 italic">"{item.request.message}"</p>
                        )}
                        <div className="flex items-center justify-between mt-2">
                          <p className="text-xs text-gray-500">
                            Status: <span className="capitalize font-medium">{item.request.status}</span>
                          </p>
                          {item.request.status === 'approved' && (
                            <Badge className="bg-emerald-100 text-emerald-800">
                              <CheckCircle className="w-3 h-3 mr-1" />
                              Approved
                            </Badge>
                          )}
                          {item.request.status === 'rejected' && (
                            <Badge className="bg-red-100 text-red-800">
                              <XCircle className="w-3 h-3 mr-1" />
                              Rejected  
                            </Badge>
                          )}
                        </div>
                      </div>
                    </Card>
                  ))}
                </div>
              </div>
            )}

            {/* Empty State */}
            {swapRequests.incoming.length === 0 && swapRequests.outgoing.length === 0 && (
              <div className="text-center py-8">
                <MessageCircle className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500">No active swap requests</p>
                <p className="text-sm text-gray-400 mt-2">
                  Start by offering days or requesting available days from other owners
                </p>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

const PaymentDashboard = ({ property, currentPropertyId }) => {
  const [selectedOwner, setSelectedOwner] = useState("owner_priya");
  const [paymentHistory, setPaymentHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const handlePaymentSuccess = (paymentDetails) => {
    console.log('Payment successful:', paymentDetails);
    
    // Add to payment history
    const newTransaction = {
      id: paymentDetails.paymentId,
      orderId: paymentDetails.orderId,
      amount: paymentDetails.amount,
      type: paymentDetails.transactionType,
      status: 'paid',
      timestamp: new Date().toISOString()
    };
    
    setPaymentHistory(prev => [newTransaction, ...prev]);
    
    // Show success message (you could use a toast library here)
    alert(`Payment of ${formatCurrency(paymentDetails.amount)} completed successfully!`);
  };

  const handlePaymentError = (error) => {
    console.error('Payment failed:', error);
    alert(`Payment failed: ${error}`);
  };

  const formatCurrency = (amount) => {
    if (amount >= 10000000) {
      return `₹${(amount / 10000000).toFixed(1)} Cr`;
    } else if (amount >= 100000) {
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

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="w-8 h-8 border-4 border-amber-600 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Property Purchase Options */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* Share Purchase */}
        <Card className="shadow-xl border-0 bg-gradient-to-br from-blue-50 to-indigo-50 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-lg font-bold text-blue-800">Purchase Property Share</CardTitle>
            <p className="text-sm text-blue-600">Become a co-owner of this luxury property</p>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="text-center p-4 bg-white/70 rounded-lg">
                <div className="text-2xl font-bold text-blue-700">₹18.5 L</div>
                <div className="text-sm text-gray-600">1/8 Share (45 days/year)</div>
              </div>
              <PaymentButton
                amount={1850000}
                propertyId={currentPropertyId}
                ownerId={selectedOwner}
                transactionType="property_purchase"
                onSuccess={handlePaymentSuccess}
                onError={handlePaymentError}
                variant="default"
                className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white"
                data-testid="purchase-share-btn"
              >
                Buy 1/8 Share
              </PaymentButton>
              <p className="text-xs text-gray-500 text-center">
                Includes legal documentation, registration fees, and first year maintenance
              </p>
            </div>
          </CardContent>
        </Card>

        {/* Maintenance Fee */}
        <Card className="shadow-xl border-0 bg-gradient-to-br from-green-50 to-emerald-50 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-lg font-bold text-green-800">Annual Maintenance</CardTitle>
            <p className="text-sm text-green-600">Property upkeep and management fees</p>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="text-center p-4 bg-white/70 rounded-lg">
                <div className="text-2xl font-bold text-green-700">₹45,000</div>
                <div className="text-sm text-gray-600">Annual Fee (1/8 Share)</div>
              </div>
              <PaymentButton
                amount={45000}
                propertyId={currentPropertyId}
                ownerId={selectedOwner}
                transactionType="maintenance_fee"
                onSuccess={handlePaymentSuccess}
                onError={handlePaymentError}
                variant="outline"
                className="w-full border-green-600 text-green-700 hover:bg-green-50"
                data-testid="maintenance-fee-btn"
              >
                Pay Maintenance Fee
              </PaymentButton>
              <p className="text-xs text-gray-500 text-center">
                Covers cleaning, utilities, repairs, and property management
              </p>
            </div>
          </CardContent>
        </Card>

        {/* Booking Deposit */}
        <Card className="shadow-xl border-0 bg-gradient-to-br from-orange-50 to-amber-50 backdrop-blur-md">
          <CardHeader className="pb-3">
            <CardTitle className="text-lg font-bold text-orange-800">Booking Deposit</CardTitle>
            <p className="text-sm text-orange-600">Secure your vacation dates</p>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="text-center p-4 bg-white/70 rounded-lg">
                <div className="text-2xl font-bold text-orange-700">₹15,000</div>
                <div className="text-sm text-gray-600">Refundable Deposit</div>
              </div>
              <PaymentButton
                amount={15000}
                propertyId={currentPropertyId}
                ownerId={selectedOwner}
                transactionType="booking_deposit"
                onSuccess={handlePaymentSuccess}
                onError={handlePaymentError}
                variant="outline"
                className="w-full border-orange-600 text-orange-700 hover:bg-orange-50"
                data-testid="booking-deposit-btn"
              >
                Pay Booking Deposit
              </PaymentButton>
              <p className="text-xs text-gray-500 text-center">
                Refunded if cancelled 30+ days in advance
              </p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Owner Selection */}
      <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
        <CardHeader>
          <CardTitle className="flex items-center">
            <Users className="w-5 h-5 mr-2 text-amber-600" />
            Payment Account
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Select value={selectedOwner} onValueChange={setSelectedOwner}>
            <SelectTrigger className="w-64" data-testid="payment-owner-selector">
              <SelectValue placeholder="Select owner account" />
            </SelectTrigger>
            <SelectContent>
              {property?.owners.map((owner) => (
                <SelectItem key={owner.id} value={owner.id}>
                  {owner.name} ({owner.ownership_share})
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </CardContent>
      </Card>

      {/* Payment Methods */}
      <PaymentMethods />

      {/* Payment History */}
      {paymentHistory.length > 0 && (
        <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
          <CardHeader>
            <CardTitle className="flex items-center">
              <CheckCircle className="w-5 h-5 mr-2 text-green-600" />
              Recent Transactions
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {paymentHistory.slice(0, 5).map((transaction) => (
                <div key={transaction.id} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                  <div>
                    <div className="font-medium text-gray-900">
                      {transaction.type.replace('_', ' ').toUpperCase()}
                    </div>
                    <div className="text-sm text-gray-500">
                      {new Date(transaction.timestamp).toLocaleString()}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="font-bold text-green-600">
                      {formatCurrency(transaction.amount)}
                    </div>
                    <Badge className="bg-green-100 text-green-800 text-xs">
                      {transaction.status}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

const PropertyDashboard = ({ properties, selectedPropertyId, onBack, onPropertySelect }) => {
  const [property, setProperty] = useState(null);
  const [schedule, setSchedule] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedYear, setSelectedYear] = useState(new Date().getFullYear());
  const [calendarData, setCalendarData] = useState({});

  // Default to first property if none selected
  const currentPropertyId = selectedPropertyId || (properties.length > 0 ? properties[0].id : null);

  useEffect(() => {
    if (currentPropertyId) {
      loadPropertyAndSchedule();
    }
  }, [currentPropertyId, selectedYear]);

  const loadPropertyAndSchedule = async () => {
    try {
      setLoading(true);
      
      // Load property data
      const propertyResponse = await axios.get(`${API}/properties/${currentPropertyId}`);
      setProperty(propertyResponse.data);
      
      // Generate optimized schedule
      const scheduleResponse = await axios.get(`${API}/schedule/${currentPropertyId}/${selectedYear}`);
      setSchedule(scheduleResponse.data);
      
      // Process calendar data
      const calendarMap = {};
      scheduleResponse.data.schedule.forEach(entry => {
        calendarMap[entry.date] = {
          owner_name: entry.owner_name,
          owner_id: entry.owner_id,
          is_peak_season: entry.is_peak_season,
          is_holiday: entry.is_holiday
        };
      });
      setCalendarData(calendarMap);
      
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getOwnerColor = (ownerId) => {
    const colors = {
      'owner_sarah': 'bg-blue-500',
      'owner_michael': 'bg-green-500', 
      'owner_jennifer': 'bg-purple-500',
      'owner_david': 'bg-orange-500',
      'owner_lisa': 'bg-pink-500',
      'owner_james': 'bg-indigo-500',
      'owner_emma': 'bg-teal-500',
      'owner_robert': 'bg-red-500',
      'owner_sophia': 'bg-yellow-500',
      'owner_alexander': 'bg-gray-600',
      'owner_olivia': 'bg-cyan-500',
      'owner_william': 'bg-rose-500'
    };
    return colors[ownerId] || 'bg-gray-500';
  };

  if (!properties.length) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-amber-50 via-cream-100 to-warm-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-lg text-gray-600">No properties found</p>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-amber-50 via-cream-100 to-warm-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-amber-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-lg text-gray-600">Optimizing SmartStay™ Schedule...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 via-cream-100 to-warm-gray-50">
      {/* Dashboard Header */}
      <div className="bg-white/80 backdrop-blur-md border-b border-amber-200/30 sticky top-0 z-50">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Button 
                variant="ghost" 
                onClick={onBack}
                className="text-gray-600 hover:text-gray-900"
                data-testid="back-to-home-btn"
              >
                <ArrowLeft className="w-4 h-4 mr-2" />
                Back to Properties
              </Button>
              <div className="h-6 w-px bg-gray-300"></div>
              <div className="flex items-center space-x-3">
                <Select value={currentPropertyId} onValueChange={onPropertySelect}>
                  <SelectTrigger className="w-64" data-testid="property-selector">
                    <SelectValue placeholder="Select property" />
                  </SelectTrigger>
                  <SelectContent>
                    {properties.map((prop) => (
                      <SelectItem key={prop.id} value={prop.id}>
                        <div className="flex items-center space-x-2">
                          <PropertyTypeIcon type={prop.property_type} className="w-4 h-4" />
                          <span>{prop.name}</span>
                        </div>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                {property && (
                  <div>
                    <h1 className="text-xl font-bold text-gray-900">SmartStay™ Dashboard</h1>
                    <p className="text-sm text-gray-600">{property.location} • {selectedYear}</p>
                  </div>
                )}
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <Button
                variant="outline"
                onClick={() => setSelectedYear(selectedYear - 1)}
                className="text-sm"
                data-testid="previous-year-btn"
              >
                {selectedYear - 1}
              </Button>
              <span className="text-lg font-semibold text-gray-900">{selectedYear}</span>
              <Button
                variant="outline"
                onClick={() => setSelectedYear(selectedYear + 1)}
                className="text-sm"
                data-testid="next-year-btn"
              >
                {selectedYear + 1}
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-6 py-8">
        <Tabs defaultValue="schedule" className="space-y-8">
          <TabsList className="grid w-full grid-cols-7 bg-white/80 backdrop-blur-md">
            <TabsTrigger value="schedule" className="data-[state=active]:bg-amber-100" data-testid="schedule-tab">
              <CalendarDays className="w-4 h-4 mr-2" />
              Schedule
            </TabsTrigger>
            <TabsTrigger value="swaps" className="data-[state=active]:bg-amber-100" data-testid="swaps-tab">
              <RefreshCw className="w-4 h-4 mr-2" />
              Day Swaps
            </TabsTrigger>
            <TabsTrigger value="maintenance" className="data-[state=active]:bg-amber-100" data-testid="maintenance-tab">
              <Activity className="w-4 h-4 mr-2" />
              IoT Health
            </TabsTrigger>
            <TabsTrigger value="investment" className="data-[state=active]:bg-amber-100" data-testid="investment-tab">
              <DollarSign className="w-4 h-4 mr-2" />
              Investment
            </TabsTrigger>
            <TabsTrigger value="payments" className="data-[state=active]:bg-amber-100" data-testid="payments-tab">
              <CreditCard className="w-4 h-4 mr-2" />
              Payments
            </TabsTrigger>
            <TabsTrigger value="analytics" className="data-[state=active]:bg-amber-100" data-testid="analytics-tab">
              <BarChart3 className="w-4 h-4 mr-2" />
              Analytics
            </TabsTrigger>
            <TabsTrigger value="owners" className="data-[state=active]:bg-amber-100" data-testid="owners-tab">
              <Users className="w-4 h-4 mr-2" />
              Co-Owners
            </TabsTrigger>
          </TabsList>

          {/* Schedule Tab */}
          <TabsContent value="schedule" className="space-y-8">
            <div className="grid lg:grid-cols-3 gap-8">
              {/* Calendar */}
              <Card className="lg:col-span-2 shadow-xl border-0 bg-white/90 backdrop-blur-md">
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <CalendarDays className="w-5 h-5 mr-2 text-amber-600" />
                    Annual Usage Calendar
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="calendar-grid">
                    {Array.from({ length: 12 }, (_, monthIndex) => {
                      const monthDate = new Date(selectedYear, monthIndex, 1);
                      const monthName = monthDate.toLocaleDateString('en-US', { month: 'long' });
                      const daysInMonth = new Date(selectedYear, monthIndex + 1, 0).getDate();
                      
                      return (
                        <div key={monthIndex} className="mb-6">
                          <h3 className="text-lg font-semibold text-gray-900 mb-3">{monthName}</h3>
                          <div className="grid grid-cols-7 gap-1">
                            {['S', 'M', 'T', 'W', 'T', 'F', 'S'].map(day => (
                              <div key={day} className="text-xs text-gray-500 text-center py-1 font-medium">
                                {day}
                              </div>
                            ))}
                            {Array.from({ length: daysInMonth }, (_, dayIndex) => {
                              const date = new Date(selectedYear, monthIndex, dayIndex + 1);
                              const dateStr = date.toISOString().split('T')[0];
                              const dayData = calendarData[dateStr];
                              
                              return (
                                <div
                                  key={dayIndex}
                                  className={`
                                    text-xs h-8 w-8 flex items-center justify-center rounded cursor-pointer
                                    ${dayData 
                                      ? `${getOwnerColor(dayData.owner_id)} text-white font-medium` 
                                      : 'bg-gray-100 text-gray-400 hover:bg-gray-200'
                                    }
                                    ${dayData?.is_peak_season ? 'ring-2 ring-yellow-400' : ''}
                                    ${dayData?.is_holiday ? 'ring-2 ring-red-400' : ''}
                                  `}
                                  title={dayData ? `${dayData.owner_name}${dayData.is_peak_season ? ' (Peak)' : ''}${dayData.is_holiday ? ' (Holiday)' : ''}` : 'Available'}
                                  data-testid={`calendar-day-${dateStr}`}
                                >
                                  {dayIndex + 1}
                                </div>
                              );
                            })}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </CardContent>
              </Card>

              {/* Legend and Stats */}
              <div className="space-y-6">
                {/* Property Info */}
                {property && (
                  <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
                    <CardHeader>
                      <CardTitle className="flex items-center">
                        <PropertyTypeIcon type={property.property_type} className="w-5 h-5 mr-2 text-amber-600" />
                        Property Details
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        <div>
                          <img 
                            src={property.image_url} 
                            alt={property.name}
                            className="w-full h-24 object-cover rounded-lg mb-3"
                          />
                        </div>
                        <div>
                          <h4 className="font-semibold text-gray-900">{property.name}</h4>
                          <p className="text-sm text-gray-600">{property.location}</p>
                          <p className="text-xs text-gray-500 mt-1">Max Occupancy: {property.max_occupancy}</p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Owner Legend */}
                <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
                  <CardHeader>
                    <CardTitle className="text-lg">Co-Owner Legend</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {property?.owners.map(owner => (
                        <div key={owner.id} className="flex items-center space-x-3">
                          <div className={`w-4 h-4 rounded ${getOwnerColor(owner.id)}`}></div>
                          <div>
                            <div className="font-medium text-sm text-gray-900">{owner.name}</div>
                            <div className="text-xs text-gray-500">{owner.ownership_share} share</div>
                          </div>
                        </div>
                      ))}
                    </div>
                    <div className="mt-4 pt-4 border-t border-gray-200">
                      <div className="flex items-center space-x-2 mb-2">
                        <div className="w-4 h-4 rounded ring-2 ring-yellow-400 bg-gray-300"></div>
                        <span className="text-xs text-gray-600">Peak Season</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 rounded ring-2 ring-red-400 bg-gray-300"></div>
                        <span className="text-xs text-gray-600">Holiday Period</span>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Optimization Score */}
                <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
                  <CardHeader>
                    <CardTitle className="flex items-center text-lg">
                      <Trophy className="w-5 h-5 mr-2 text-amber-600" />
                      Optimization Score
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-center mb-4">
                      <div className="text-3xl font-bold text-emerald-600" data-testid="conflict-resolution-score">
                        {schedule ? Math.round(schedule.conflict_resolution_score * 100) : 0}%
                      </div>
                      <p className="text-sm text-gray-600">Conflict Resolution</p>
                    </div>
                    <Progress 
                      value={schedule ? schedule.conflict_resolution_score * 100 : 0} 
                      className="mb-4"
                    />
                    <p className="text-xs text-gray-500 text-center">
                      SmartStay™ successfully resolved scheduling conflicts while maximizing owner satisfaction
                    </p>
                  </CardContent>
                </Card>
              </div>
            </div>
          </TabsContent>

          {/* Swaps Tab */}
          <TabsContent value="swaps" className="space-y-8">
            <SwapsManager 
              property={property} 
              currentPropertyId={currentPropertyId} 
              selectedYear={selectedYear}
            />
          </TabsContent>

          {/* IoT Health Tab */}
          <TabsContent value="maintenance" className="space-y-8">
            <IoTDashboard 
              property={property} 
              currentPropertyId={currentPropertyId}
            />
          </TabsContent>

          {/* Investment Tab */}
          <TabsContent value="investment" className="space-y-8">
            <InvestmentDashboard 
              property={property} 
              currentPropertyId={currentPropertyId}
            />
          </TabsContent>

          {/* Payments Tab */}
          <TabsContent value="payments" className="space-y-8">
            <PaymentDashboard 
              property={property} 
              currentPropertyId={currentPropertyId}
            />
          </TabsContent>

          {/* Analytics Tab */}
          <TabsContent value="analytics" className="space-y-8">
            <div className="grid md:grid-cols-2 gap-8">
              {/* Peak Week Distribution */}
              <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
                <CardHeader>
                  <CardTitle>Peak Season Distribution</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {property?.owners.map(owner => {
                      const peakDays = schedule?.peak_week_distribution[owner.id] || 0;
                      const totalDays = schedule?.optimization_summary.owner_allocations[owner.id] || 0;
                      const percentage = totalDays > 0 ? (peakDays / totalDays * 100) : 0;
                      
                      return (
                        <div key={owner.id} data-testid={`peak-distribution-${owner.id}`}>
                          <div className="flex justify-between items-center mb-2">
                            <span className="text-sm font-medium text-gray-900">{owner.name}</span>
                            <span className="text-sm text-gray-600">{peakDays} peak days</span>
                          </div>
                          <Progress value={percentage} className="h-2" />
                          <p className="text-xs text-gray-500 mt-1">
                            {Math.round(percentage)}% of their total allocation
                          </p>
                        </div>
                      );
                    })}
                  </div>
                </CardContent>
              </Card>

              {/* Allocation Efficiency */}
              <Card className="shadow-xl border-0 bg-white/90 backdrop-blur-md">
                <CardHeader>
                  <CardTitle>Allocation Efficiency</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-center mb-6">
                    <div className="text-4xl font-bold text-emerald-600" data-testid="allocation-efficiency">
                      {schedule ? Math.round(schedule.optimization_summary.allocation_efficiency * 100) : 0}%
                    </div>
                    <p className="text-sm text-gray-600">Target Achievement</p>
                  </div>
                  
                  <div className="space-y-3">
                    {property?.owners.map(owner => {
                      const allocated = schedule?.optimization_summary.owner_allocations[owner.id] || 0;
                      const target = schedule?.optimization_summary.target_allocations[owner.id] || 0;
                      const efficiency = target > 0 ? (allocated / target * 100) : 0;
                      
                      return (
                        <div key={owner.id} className="flex justify-between items-center">
                          <span className="text-sm text-gray-600">{owner.name}</span>
                          <div className="text-right">
                            <div className="text-sm font-medium text-gray-900">{allocated}/{target} days</div>
                            <div className="text-xs text-gray-500">{Math.round(efficiency)}%</div>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Owners Tab */}
          <TabsContent value="owners" className="space-y-8">
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {property?.owners.map(owner => (
                <Card key={owner.id} className="shadow-xl border-0 bg-white/90 backdrop-blur-md" data-testid={`owner-card-${owner.id}`}>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <div className={`w-4 h-4 rounded mr-3 ${getOwnerColor(owner.id)}`}></div>
                      {owner.name}
                    </CardTitle>
                    <Badge variant="secondary" className="w-fit">
                      {owner.ownership_share} ownership
                    </Badge>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div>
                        <h4 className="text-sm font-medium text-gray-900 mb-2">Season Preferences</h4>
                        <div className="grid grid-cols-2 gap-2">
                          {Object.entries(owner.season_preferences).map(([season, pref]) => (
                            <div key={season} className="text-xs">
                              <span className="capitalize font-medium">{season}:</span>
                              <Badge 
                                variant={pref === 'must_have' ? 'default' : pref === 'prefer' ? 'secondary' : 'outline'}
                                className="ml-1 text-xs"
                              >
                                {pref.replace('_', ' ')}
                              </Badge>
                            </div>
                          ))}
                        </div>
                      </div>
                      
                      <div>
                        <h4 className="text-sm font-medium text-gray-900 mb-2">Allocated Days</h4>
                        <div className="text-2xl font-bold text-emerald-600">
                          {schedule?.optimization_summary.owner_allocations[owner.id] || 0}
                        </div>
                        <p className="text-xs text-gray-500">
                          Target: {schedule?.optimization_summary.target_allocations[owner.id] || 0} days
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />}>
            <Route index element={<LandingPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;