/** Test configuration - reads API key from environment. */
export const API_KEY = process.env.NEXT_PUBLIC_API_KEY || 
  (typeof window !== 'undefined' ? localStorage.getItem('mfd_api_key') : '') || 
  'mfd_local_dev_new_8f3k2m9n4p7q1w5e6r8t9y0u2i3o4p5a6s7d8f9g';

export const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';
export const BASE_URL = process.env.NEXT_PUBLIC_BASE_URL || 'http://localhost:3000';