import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || (import.meta.env.DEV ? 'http://localhost:8080' : '')

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface ContactFormData {
  name: string
  email: string
  message: string
  website: string
}

export interface ContactResponse {
  success: boolean
  message: string
}

export const sendContactMessage = async (data: ContactFormData): Promise<ContactResponse> => {
  if (!API_BASE_URL) {
    return { success: false, message: 'The contact form is temporarily unavailable until the backend is deployed.' }
  }

  try {
    const response = await apiClient.post<ContactResponse>('/api/contact', data)
    return response.data
  } catch (error) {
    if (axios.isAxiosError<ContactResponse>(error) && error.response?.data?.message) {
      return error.response.data
    }
    if (axios.isAxiosError(error) && !error.response) {
      throw new Error('Could not connect to server. Please try again later.')
    }
    throw error
  }
}
