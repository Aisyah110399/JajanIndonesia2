document.addEventListener('DOMContentLoaded', function() {
    // Handle quantity updates in cart
    const cartQuantityInputs = document.querySelectorAll('.cart-quantity-input');
    
    if (cartQuantityInputs.length > 0) {
        cartQuantityInputs.forEach(input => {
            input.addEventListener('change', function() {
                const cartItemId = this.getAttribute('data-item-id');
                const formId = `update-cart-form-${cartItemId}`;
                const form = document.getElementById(formId);
                const formData = new FormData(form);
                
                fetch(form.action, {
                    method: 'POST',
                    body: formData,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest'
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // Update item total
                        const itemTotalElement = document.getElementById(`item-total-${cartItemId}`);
                        if (itemTotalElement) {
                            itemTotalElement.textContent = new Intl.NumberFormat('id-ID', { 
                                style: 'currency', 
                                currency: 'IDR' 
                            }).format(data.item_total);
                        }
                        
                        // Update cart total
                        const cartTotalElement = document.getElementById('cart-total');
                        if (cartTotalElement) {
                            cartTotalElement.textContent = new Intl.NumberFormat('id-ID', { 
                                style: 'currency', 
                                currency: 'IDR' 
                            }).format(data.cart_total);
                        }
                        
                        // Update cart count
                        const cartCountBadge = document.getElementById('cart-count');
                        if (cartCountBadge) {
                            cartCountBadge.textContent = data.cart_count;
                        }
                    }
                })
                .catch(error => {
                    console.error('Error updating cart:', error);
                });
            });
            
            // Add quantity buttons functionality
            const minusBtn = input.previousElementSibling;
            const plusBtn = input.nextElementSibling;
            
            minusBtn.addEventListener('click', function() {
                let value = parseInt(input.value);
                if (value > 1) {
                    input.value = value - 1;
                    input.dispatchEvent(new Event('change'));
                } else if (value === 1) {
                    // Show remove confirmation
                    if (confirm('Are you sure you want to remove this item from your cart?')) {
                        const cartItemId = input.getAttribute('data-item-id');
                        const removeForm = document.getElementById(`remove-cart-form-${cartItemId}`);
                        removeForm.submit();
                    }
                }
            });
            
            plusBtn.addEventListener('click', function() {
                let value = parseInt(input.value);
                let max = parseInt(input.getAttribute('max') || 100);
                if (value < max) {
                    input.value = value + 1;
                    input.dispatchEvent(new Event('change'));
                }
            });
        });
    }
    
    // Handle cart item removals
    const removeButtons = document.querySelectorAll('.remove-cart-item');
    
    if (removeButtons.length > 0) {
        removeButtons.forEach(button => {
            button.addEventListener('click', function(e) {
                e.preventDefault();
                
                if (confirm('Are you sure you want to remove this item from your cart?')) {
                    const cartItemId = this.getAttribute('data-item-id');
                    const form = document.getElementById(`remove-cart-form-${cartItemId}`);
                    const formData = new FormData(form);
                    
                    fetch(form.action, {
                        method: 'POST',
                        body: formData,
                        headers: {
                            'X-Requested-With': 'XMLHttpRequest'
                        }
                    })
                    .then(response => response.json())
                    .then(data => {
                        if (data.success) {
                            // Remove the cart item row
                            const cartRow = document.getElementById(`cart-row-${cartItemId}`);
                            if (cartRow) {
                                cartRow.remove();
                            }
                            
                            // Update cart total
                            const cartTotalElement = document.getElementById('cart-total');
                            if (cartTotalElement) {
                                cartTotalElement.textContent = new Intl.NumberFormat('id-ID', { 
                                    style: 'currency', 
                                    currency: 'IDR' 
                                }).format(data.cart_total);
                            }
                            
                            // Update cart count
                            const cartCountBadge = document.getElementById('cart-count');
                            if (cartCountBadge) {
                                cartCountBadge.textContent = data.cart_count;
                            }
                            
                            // If cart is empty, refresh the page to show empty cart message
                            if (data.cart_count === 0) {
                                window.location.reload();
                            }
                        }
                    })
                    .catch(error => {
                        console.error('Error removing item:', error);
                    });
                }
            });
        });
    }
    
    // Checkout form validation
    const checkoutForm = document.getElementById('checkout-form');
    
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', function(e) {
            const shippingAddress = document.getElementById('shipping-address').value;
            const paymentMethod = document.querySelector('input[name="payment_method"]:checked');
            
            if (!shippingAddress.trim()) {
                e.preventDefault();
                alert('Please enter a shipping address');
                return false;
            }
            
            if (!paymentMethod) {
                e.preventDefault();
                alert('Please select a payment method');
                return false;
            }
            
            return true;
        });
    }
});
