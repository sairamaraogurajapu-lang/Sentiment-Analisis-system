export const validateText = (text) => {
  if (!text || text.trim().length === 0) {
    return { valid: false, message: 'Text cannot be empty' }
  }
  
  if (text.length > 5000) {
    return { valid: false, message: 'Text cannot exceed 5000 characters' }
  }
  
  if (text.trim().length < 3) {
    return { valid: false, message: 'Text must be at least 3 characters' }
  }
  
  return { valid: true, message: '' }
}