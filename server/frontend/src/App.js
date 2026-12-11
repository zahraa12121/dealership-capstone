import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import Dealers from "./components/Dealers/Dealers";
import Dealer from "./components/Dealers/Dealer";
import PostReview from "./components/Dealers/PostReview";
import Login from "./components/Login/Login";
import Register from "./components/Register/Register";

function SimplePage({ title, children }) {
  return <div><h1>{title}</h1><p>{children}</p><a href="/">Back to Home</a></div>;
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<Dealers />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/dealer/:id" element={<Dealer />} />
      <Route path="/postreview/:id" element={<PostReview />} />
      <Route path="/about" element={<SimplePage title="About Us">Welcome to our car dealership application.</SimplePage>} />
      <Route path="/contact" element={<SimplePage title="Contact Us">Contact our dealership team for assistance.</SimplePage>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
export default App;
