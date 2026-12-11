import React, { useState } from 'react';
import './Register.css';
import Header from '../Header/Header';

export default function Register() {
  const [form, setForm] = useState({
    userName: '', password: '', confirmPassword: '',
    firstName: '', lastName: '', email: ''
  });
  const [error, setError] = useState('');

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    if (!form.userName || !form.password) {
      setError('Username and password are required.');
      return;
    }
    if (form.password !== form.confirmPassword) {
      setError('Passwords do not match.');
      return;
    }
    try {
      const response = await fetch('/djangoapp/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form)
      });
      const result = await response.json();
      if (!response.ok) {
        setError(result.message || 'Registration failed.');
        return;
      }
      sessionStorage.setItem('username', result.userName);
      sessionStorage.setItem('firstname', form.firstName);
      sessionStorage.setItem('lastname', form.lastName);
      window.location.href = '/';
    } catch {
      setError('Could not connect to the server.');
    }
  };

  return (
    <div>
      <Header />
      <form className="register_container" onSubmit={submit}>
        <h2 className="header">Register</h2>
        <div className="inputs">
          <input className="input_field" name="userName" placeholder="Username" value={form.userName} onChange={update} required />
          <input className="input_field" name="firstName" placeholder="First name" value={form.firstName} onChange={update} />
          <input className="input_field" name="lastName" placeholder="Last name" value={form.lastName} onChange={update} />
          <input className="input_field" name="email" type="email" placeholder="Email" value={form.email} onChange={update} />
          <input className="input_field" name="password" type="password" placeholder="Password" value={form.password} onChange={update} required />
          <input className="input_field" name="confirmPassword" type="password" placeholder="Confirm password" value={form.confirmPassword} onChange={update} required />
        </div>
        {error && <p style={{ color: 'red', textAlign: 'center' }}>{error}</p>}
        <div className="submit_panel">
          <button className="submit" type="submit">Create Account</button>
        </div>
        <p style={{ textAlign: 'center' }}><a href="/login">Already registered? Login</a></p>
      </form>
    </div>
  );
}
