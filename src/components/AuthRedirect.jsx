// Allow access to login/register pages - don't redirect authenticated users
// They can access these pages to log in with a different account or create a new one
const AuthRedirect = ({ children }) => {
  // Always allow access - no redirect needed
  return children
}

export default AuthRedirect

