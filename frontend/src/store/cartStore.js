import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import toast from 'react-hot-toast';

export const useCartStore = create(
  persist(
    (set, get) => ({
      items: [],
      isLoading: false,

      // Add item to cart
      addItem: (product, quantity = 1) => {
        const { items } = get();
        const existingItem = items.find(item => item.product.id === product.id);

        if (existingItem) {
          // Update quantity if item already exists
          set({
            items: items.map(item =>
              item.product.id === product.id
                ? { ...item, quantity: item.quantity + quantity }
                : item
            ),
          });
          toast.success(`Updated ${product.name} quantity in cart`);
        } else {
          // Add new item
          set({
            items: [...items, { product, quantity }],
          });
          toast.success(`Added ${product.name} to cart`);
        }
      },

      // Remove item from cart
      removeItem: (productId) => {
        const { items } = get();
        const item = items.find(item => item.product.id === productId);
        
        set({
          items: items.filter(item => item.product.id !== productId),
        });
        
        if (item) {
          toast.success(`Removed ${item.product.name} from cart`);
        }
      },

      // Update item quantity
      updateQuantity: (productId, quantity) => {
        if (quantity <= 0) {
          get().removeItem(productId);
          return;
        }

        const { items } = get();
        set({
          items: items.map(item =>
            item.product.id === productId
              ? { ...item, quantity }
              : item
          ),
        });
      },

      // Clear entire cart
      clearCart: () => {
        set({ items: [] });
        toast.success('Cart cleared');
      },

      // Get cart totals
      getCartTotals: () => {
        const { items } = get();
        const subtotal = items.reduce(
          (total, item) => total + (item.product.price * item.quantity),
          0
        );
        const tax = subtotal * 0.18; // 18% GST
        const delivery = subtotal > 500 ? 0 : 50; // Free delivery above ₹500
        const total = subtotal + tax + delivery;

        return {
          subtotal: Number(subtotal.toFixed(2)),
          tax: Number(tax.toFixed(2)),
          delivery: Number(delivery.toFixed(2)),
          total: Number(total.toFixed(2)),
          itemCount: items.reduce((count, item) => count + item.quantity, 0),
        };
      },

      // Get cart items count
      getItemCount: () => {
        const { items } = get();
        return items.reduce((count, item) => count + item.quantity, 0);
      },

      // Check if product is in cart
      isInCart: (productId) => {
        const { items } = get();
        return items.some(item => item.product.id === productId);
      },

      // Get item quantity in cart
      getItemQuantity: (productId) => {
        const { items } = get();
        const item = items.find(item => item.product.id === productId);
        return item ? item.quantity : 0;
      },

      // Load cart (useful for initialization)
      loadCart: () => {
        // Cart is automatically loaded from localStorage via persist middleware
        // This function can be used for any additional initialization logic
      },

      // Validate cart items (check if products are still available)
      validateCart: async () => {
        // This would typically make API calls to check product availability
        // For now, we'll just return true
        return true;
      },
    }),
    {
      name: 'cart-storage',
      partialize: (state) => ({
        items: state.items,
      }),
    }
  )
);