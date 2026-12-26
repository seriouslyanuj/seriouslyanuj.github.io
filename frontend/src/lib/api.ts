import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || (import.meta.env.DEV ? 'http://localhost:8080' : '')
const WEB3FORMS_ACCESS_KEY = import.meta.env.VITE_WEB3FORMS_ACCESS_KEY?.trim()

// Retained for future FastAPI integrations; the contact form uses Web3Forms.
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
  if (!WEB3FORMS_ACCESS_KEY) {
    return { success: false, message: 'The contact form is not configured. Please use the email link instead.' }
  }

  // Reject submissions that fill the existing hidden honeypot field.
  if (data.website?.trim()) {
    return { success: false, message: 'Invalid submission.' }
  }

  const formData = new FormData()
  formData.append('access_key', WEB3FORMS_ACCESS_KEY)
  formData.append('name', data.name.trim())
  formData.append('email', data.email.trim())
  formData.append('message', data.message.trim())
  formData.append('subject', 'New Portfolio Enquiry')
  formData.append('from_name', 'Anuj Gupta Portfolio')

  try {
    const response = await fetch('https://api.web3forms.com/submit', {
      method: 'POST',
      body: formData,
    })
    const result = await response.json()

    if (response.ok && result.success === true) {
      return { success: true, message: 'Message sent successfully!' }
    }

    return {
      success: false,
      message: result.message || result.body?.message || 'Submission failed. Please try again.',
    }
  } catch {
    return { success: false, message: 'Unable to send message. Please try again later.' }
  }
}
