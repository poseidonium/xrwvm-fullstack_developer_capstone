import React, { useState } from 'react';
import Header from '../Header/Header';
import './Register.css';

const Register = () => {
  const [form, setForm] = useState({
    userName: '',
    firstName: '',
    lastName: '',
    email: '',
    password: ''
  });

  const fields = [
    ['userName', 'Username', 'text'],
    ['firstName', 'First Name', 'text'],
    ['lastName', 'Last Name', 'text'],
    ['email', 'Email', 'email'],
    ['password', 'Password', 'password']
  ];

  const register = async (e) => {
    e.preventDefault();

    const response = await fetch('/djangoapp/register', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(form)
    });

    const data = await response.json();

    if (data.status === 'Authenticated') {
      sessionStorage.setItem('username', data.userName);
      sessionStorage.setItem('firstname', data.firstName);
      sessionStorage.setItem('lastname', data.lastName);
      window.location.href = '/';
    } else {
      alert(data.status || 'Registration failed');
    }
  };

  return (
    <div>
      <Header />
      <div className="container mt-5">
        <h2>Register</h2>
        <form onSubmit={register} style={{maxWidth: 450}}>
          {fields.map(([key, label, type]) => (
            <div className="mb-3" key={key}>
              <label htmlFor={key}>{label}</label>
              <input
                id={key}
                name={key}
                type={type}
                className="form-control"
                placeholder={label}
                value={form[key]}
                required
                onChange={e => setForm({
                  ...form, [key]: e.target.value
                })}
              />
            </div>
          ))}
          <button className="btn btn-primary" type="submit">
            Register
          </button>
        </form>
      </div>
    </div>
  );
};

export default Register;
