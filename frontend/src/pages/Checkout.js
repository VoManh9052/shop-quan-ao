import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { CreditCard, Smartphone, Truck, MapPin, Tag } from 'lucide-react';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import { toast } from 'sonner';
import axios from 'axios';

const Checkout = () => {
  const { cart, getCartTotal, clearCart } = useCart();
  const { user } = useAuth();
  const navigate = useNavigate();
  
  const [formData, setFormData] = useState({
    shipping_address: user?.address || '',
    payment_method: 'vnpay',
    phone: user?.phone || '',
    notes: ''
  });
  const [discountCode, setDiscountCode] = useState('');
  const [discount, setDiscount] = useState(null);
  const [loading, setLoading] = useState(false);
  const [discountLoading, setDiscountLoading] = useState(false);

  const paymentMethods = [
    {
      id: 'vnpay',
      name: 'VNPay',
      icon: <CreditCard className="w-6 h-6" />,
      description: 'Thanh toán qua VNPay'
    },
    {
      id: 'momo',
      name: 'MoMo',
      icon: <Smartphone className="w-6 h-6" />,
      description: 'Ví điện tử MoMo'
    },
    {
      id: 'visa',
      name: 'Visa/Mastercard',
      icon: <CreditCard className="w-6 h-6" />,
      description: 'Thẻ tín dụng/ghi nợ'
    },
    {
      id: 'cod',
      name: 'Thanh toán khi nhận hàng',
      icon: <Truck className="w-6 h-6" />,
      description: 'Thanh toán bằng tiền mặt khi nhận hàng'
    }
  ];

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleApplyDiscount = async () => {
    if (!discountCode.trim()) {
      toast.error('Vui lòng nhập mã khuyến mãi');
      return;
    }

    setDiscountLoading(true);
    try {
      const response = await axios.post(`/promotions/validate?code=${discountCode}&total_amount=${getCartTotal()}`);
      setDiscount(response.data);
      toast.success('Áp dụng mã khuyến mãi thành công!');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Mã khuyến mãi không hợp lệ');
      setDiscount(null);
    } finally {
      setDiscountLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.shipping_address.trim()) {
      toast.error('Vui lòng nhập địa chỉ giao hàng');
      return;
    }
    
    if (!formData.phone.trim()) {
      toast.error('Vui lòng nhập số điện thoại');
      return;
    }

    setLoading(true);
    
    try {
      const orderData = {
        items: cart.map(item => ({
          product_id: item.id,
          name: item.name,
          price: item.price,
          quantity: item.quantity,
          size: item.size,
          color: item.color
        })),
        shipping_address: formData.shipping_address,
        payment_method: formData.payment_method,
        discount_code: discountCode || null
      };

      const response = await axios.post('/orders', orderData);
      
      // Simulate payment process
      if (formData.payment_method !== 'cod') {
        // Redirect to payment gateway simulation
        const paymentWindow = window.open(
          `data:text/html,<html><body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
            <h2>Trang thanh toán ${paymentMethods.find(p => p.id === formData.payment_method)?.name}</h2>
            <p>Đơn hàng: ${response.data.id}</p>
            <p>Số tiền: ${response.data.total_amount.toLocaleString('vi-VN')}đ</p>
            <div style="margin: 30px 0;">
              <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200' viewBox='0 0 200 200'%3E%3Crect width='200' height='200' fill='%23f0f0f0'/%3E%3Ctext x='100' y='100' font-family='Arial' font-size='14' text-anchor='middle' fill='%23666'%3EQR Code Demo%3C/text%3E%3C/svg%3E" alt="QR Code" />
            </div>
            <p>Quét mã QR để thanh toán hoặc</p>
            <button onclick="window.close()" style="background: #4CAF50; color: white; padding: 15px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; margin: 10px;">
              Hoàn thành thanh toán
            </button>
            <button onclick="window.close()" style="background: #f44336; color: white; padding: 15px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; margin: 10px;">
              Hủy thanh toán
            </button>
          </body></html>`,
          'payment',
          'width=500,height=600,scrollbars=yes,resizable=yes'
        );
        
        // Check when payment window is closed
        const checkClosed = setInterval(() => {
          if (paymentWindow.closed) {
            clearInterval(checkClosed);
            // Assume payment successful for demo
            toast.success('Thanh toán thành công!');
            clearCart();
            navigate('/profile?tab=orders');
          }
        }, 1000);
      } else {
        toast.success('Đặt hàng thành công! Bạn sẽ thanh toán khi nhận hàng.');
        clearCart();
        navigate('/profile?tab=orders');
      }
    } catch (error) {
      console.error('Checkout error:', error);
      toast.error('Có lỗi xảy ra khi đặt hàng. Vui lòng thử lại.');
    } finally {
      setLoading(false);
    }
  };

  const subtotal = getCartTotal();
  const discountAmount = discount?.discount_amount || 0;
  const total = subtotal - discountAmount;

  if (cart.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Giỏ hàng trống
          </h2>
          <p className="text-gray-600 mb-6">
            Hãy thêm sản phẩm vào giỏ hàng trước khi thanh toán
          </p>
          <button
            onClick={() => navigate('/shop')}
            className="btn-primary"
          >
            Tiếp tục mua sắm
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Thanh toán</h1>

        <div className="lg:grid lg:grid-cols-3 lg:gap-8">
          {/* Checkout Form */}
          <div className="lg:col-span-2">
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Shipping Information */}
              <div className="bg-white rounded-xl shadow-sm p-6">
                <h2 className="text-xl font-semibold text-gray-900 mb-6 flex items-center">
                  <MapPin className="w-6 h-6 mr-2" />
                  Thông tin giao hàng
                </h2>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Họ và tên *
                    </label>
                    <input
                      type="text"
                      value={user?.full_name || ''}
                      className="form-input"
                      disabled
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Số điện thoại *
                    </label>
                    <input
                      type="tel"
                      name="phone"
                      value={formData.phone}
                      onChange={handleInputChange}
                      className="form-input"
                      required
                    />
                  </div>
                </div>
                
                <div className="mt-4">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Địa chỉ giao hàng *
                  </label>
                  <textarea
                    name="shipping_address"
                    value={formData.shipping_address}
                    onChange={handleInputChange}
                    rows="3"
                    className="form-input"
                    placeholder="Nhập địa chỉ đầy đủ..."
                    required
                  />
                </div>
                
                <div className="mt-4">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Ghi chú đơn hàng
                  </label>
                  <textarea
                    name="notes"
                    value={formData.notes}
                    onChange={handleInputChange}
                    rows="2"
                    className="form-input"
                    placeholder="Ghi chú đặc biệt cho đơn hàng..."
                  />
                </div>
              </div>

              {/* Payment Method */}
              <div className="bg-white rounded-xl shadow-sm p-6">
                <h2 className="text-xl font-semibold text-gray-900 mb-6">
                  Phương thức thanh toán
                </h2>
                
                <div className="space-y-3">
                  {paymentMethods.map((method) => (
                    <label
                      key={method.id}
                      className={`flex items-center p-4 border rounded-lg cursor-pointer transition-colors ${
                        formData.payment_method === method.id
                          ? 'border-blue-500 bg-blue-50'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <input
                        type="radio"
                        name="payment_method"
                        value={method.id}
                        checked={formData.payment_method === method.id}
                        onChange={handleInputChange}
                        className="sr-only"
                      />
                      <div className="flex items-center space-x-3">
                        <div className="text-blue-600">{method.icon}</div>
                        <div>
                          <div className="font-medium text-gray-900">{method.name}</div>
                          <div className="text-sm text-gray-500">{method.description}</div>
                        </div>
                      </div>
                    </label>
                  ))}
                </div>
              </div>
            </form>
          </div>

          {/* Order Summary */}
          <div className="lg:col-span-1 mt-8 lg:mt-0">
            <div className="bg-white rounded-xl shadow-sm p-6 sticky top-8">
              <h2 className="text-xl font-semibold text-gray-900 mb-6">
                Đơn hàng của bạn
              </h2>
              
              {/* Cart Items */}
              <div className="space-y-4 mb-6">
                {cart.map((item) => (
                  <div key={`${item.id}-${item.size}-${item.color}`} className="flex space-x-3">
                    <img
                      src={item.image || 'https://via.placeholder.com/60x60?text=No+Image'}
                      alt={item.name}
                      className="w-15 h-15 object-cover rounded-lg"
                    />
                    <div className="flex-1 min-w-0">
                      <h4 className="text-sm font-medium text-gray-900 line-clamp-2">
                        {item.name}
                      </h4>
                      <p className="text-xs text-gray-500">
                        {item.size} - {item.color} - SL: {item.quantity}
                      </p>
                      <p className="text-sm font-medium text-blue-600">
                        {(item.price * item.quantity).toLocaleString('vi-VN')}đ
                      </p>
                    </div>
                  </div>
                ))}
              </div>

              {/* Discount Code */}
              <div className="border-t border-gray-200 pt-4 mb-4">
                <div className="flex space-x-2">
                  <input
                    type="text"
                    value={discountCode}
                    onChange={(e) => setDiscountCode(e.target.value)}
                    placeholder="Mã khuyến mãi"
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <button
                    type="button"
                    onClick={handleApplyDiscount}
                    disabled={discountLoading}
                    className="btn-secondary px-4 py-2 flex items-center"
                  >
                    {discountLoading ? (
                      <div className="spinner w-4 h-4"></div>
                    ) : (
                      <Tag className="w-4 h-4" />
                    )}
                  </button>
                </div>
                {discount && (
                  <div className="mt-2 text-sm text-green-600">
                    ✓ {discount.description}
                  </div>
                )}
              </div>

              {/* Order Total */}
              <div className="space-y-3 border-t border-gray-200 pt-4">
                <div className="flex justify-between text-gray-600">
                  <span>Tạm tính</span>
                  <span>{subtotal.toLocaleString('vi-VN')}đ</span>
                </div>
                
                {discountAmount > 0 && (
                  <div className="flex justify-between text-green-600">
                    <span>Giảm giá</span>
                    <span>-{discountAmount.toLocaleString('vi-VN')}đ</span>
                  </div>
                )}
                
                <div className="flex justify-between text-gray-600">
                  <span>Phí vận chuyển</span>
                  <span className="text-green-600">Miễn phí</span>
                </div>
                
                <div className="flex justify-between text-lg font-bold text-gray-900 border-t border-gray-200 pt-3">
                  <span>Tổng cộng</span>
                  <span>{total.toLocaleString('vi-VN')}đ</span>
                </div>
              </div>

              <button
                onClick={handleSubmit}
                disabled={loading}
                className="w-full btn-primary py-4 text-lg font-semibold mt-6 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <>
                    <div className="spinner w-5 h-5 mr-2"></div>
                    Đang xử lý...
                  </>
                ) : (
                  'Đặt hàng'
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Checkout;