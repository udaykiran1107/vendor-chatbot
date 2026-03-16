import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface VendorState {
  vendorId: string | null;
  vendorName: string | null;
  email: string | null;
  isAuthenticated: boolean;
  setVendor: (vendorId: string, vendorName: string, email: string) => void;
  logout: () => void;
}

export const useVendorStore = create<VendorState>()(
  persist(
    (set) => ({
      vendorId: null,
      vendorName: null,
      email: null,
      isAuthenticated: false,
      setVendor: (vendorId, vendorName, email) =>
        set({ vendorId, vendorName, email, isAuthenticated: true }),
      logout: () =>
        set({
          vendorId: null,
          vendorName: null,
          email: null,
          isAuthenticated: false,
        }),
    }),
    {
      name: 'vendor-storage',
    }
  )
);
