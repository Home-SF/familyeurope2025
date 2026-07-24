// Firebase project config for the Family Europe 2025 trip site.
// These values are safe to be public — Firebase access control is enforced
// by separate security rules, not by hiding this config.
window.firebaseConfig = {
  apiKey: "AIzaSyCkh1v7YXDKnBZERXR_py8hNG4HfSAyCfE",
  authDomain: "family-europe-2025.firebaseapp.com",
  projectId: "family-europe-2025",
  storageBucket: "family-europe-2025.firebasestorage.app",
  messagingSenderId: "562559625077",
  appId: "1:562559625077:web:e0ad31eed2b35aa46c553c",
  // Trip-specific config (used by photos.js)
  photoCollection: "photos",   // Firestore collection name for this trip's photos
  tripId: "family-europe-2025" // Used for cross-trip search & metadata
};
