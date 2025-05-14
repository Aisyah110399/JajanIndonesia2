document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    if (tooltips.length > 0) {
        Array.from(tooltips).map(tooltip => new bootstrap.Tooltip(tooltip));
    }

    // Initialize popovers
    const popovers = document.querySelectorAll('[data-bs-toggle="popover"]');
    if (popovers.length > 0) {
        Array.from(popovers).map(popover => new bootstrap.Popover(popover));
    }

    // Handle product search form
    const searchForm = document.getElementById('search-form');
    if (searchForm) {
        searchForm.addEventListener('submit', function(e) {
            const searchInput = document.getElementById('search-input');
            if (searchInput.value.trim() === '') {
                e.preventDefault();
                searchInput.focus();
            }
        });
    }

    // Handle rating stars selection
    const ratingStars = document.querySelectorAll('.rating-star');
    if (ratingStars.length > 0) {
        ratingStars.forEach(star => {
            star.addEventListener('click', function() {
                const value = this.getAttribute('data-value');
                document.getElementById('rating-value').value = value;
                
                // Update visual state of stars
                ratingStars.forEach(s => {
                    const starValue = s.getAttribute('data-value');
                    if (starValue <= value) {
                        s.classList.add('fas');
                        s.classList.remove('far');
                    } else {
                        s.classList.add('far');
                        s.classList.remove('fas');
                    }
                });
            });
        });
    }

    // Product quantity selector
    const quantityInputs = document.querySelectorAll('.quantity-input');
    if (quantityInputs.length > 0) {
        quantityInputs.forEach(input => {
            const minusBtn = input.previousElementSibling;
            const plusBtn = input.nextElementSibling;
            
            minusBtn.addEventListener('click', function() {
                let value = parseInt(input.value);
                if (value > 1) {
                    input.value = value - 1;
                }
            });
            
            plusBtn.addEventListener('click', function() {
                let value = parseInt(input.value);
                let max = parseInt(input.getAttribute('max') || 100);
                if (value < max) {
                    input.value = value + 1;
                }
            });
            
            input.addEventListener('change', function() {
                let value = parseInt(input.value);
                let min = parseInt(input.getAttribute('min') || 1);
                let max = parseInt(input.getAttribute('max') || 100);
                
                if (value < min) {
                    input.value = min;
                } else if (value > max) {
                    input.value = max;
                }
            });
        });
    }

    // Ajax add to cart functionality
    const addToCartButtons = document.querySelectorAll('.ajax-add-to-cart');
    if (addToCartButtons.length > 0) {
        addToCartButtons.forEach(button => {
            button.addEventListener('click', function(e) {
                e.preventDefault();
                
                const productId = this.getAttribute('data-product-id');
                const form = document.getElementById(`add-to-cart-form-${productId}`);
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
                        // Update cart count
                        const cartCountBadge = document.getElementById('cart-count');
                        if (cartCountBadge) {
                            cartCountBadge.textContent = data.cart_count;
                        }
                        
                        // Show success toast
                        const toast = new bootstrap.Toast(document.getElementById('cart-toast'));
                        toast.show();
                    }
                })
                .catch(error => {
                    console.error('Error adding to cart:', error);
                });
            });
        });
    }

    // Category filter in products page
    const categoryFilter = document.getElementById('category-filter');
    if (categoryFilter) {
        categoryFilter.addEventListener('change', function() {
            document.getElementById('category-form').submit();
        });
    }
});
