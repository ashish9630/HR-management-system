import { useState } from "react";
import { useNavigate } from "react-router-dom";
import API from "../api/axiosInstance";
import Navbar from "../components/Navbar";

function AddEmployee() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    username: "",
    email: "",
  });

  const [error, setError] = useState("");

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setError("");

    try {
      await API.post("/employees/", form);
      navigate("/dashboard");
    } catch (err) {
      setError("Employee add nahi ho pa raha. Email unique hona chahiye.");
    }
  };

  return (
    <>
      <Navbar />

      <div className="form-container">
        <form className="form-card" onSubmit={handleSubmit}>
          <h2>Add Employee</h2>

          {error && <p className="error">{error}</p>}

          <input
            name="username"
            placeholder="Username"
            value={form.username}
            onChange={handleChange}
            required
          />

          <input
            name="email"
            type="email"
            placeholder="Email"
            value={form.email}
            onChange={handleChange}
            required
          />

          <button type="submit">Save Employee</button>
        </form>
      </div>
    </>
  );
}

export default AddEmployee;