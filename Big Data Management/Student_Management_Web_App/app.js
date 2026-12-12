const express = require('express');
const mongoose = require('mongoose');
const methodOverride = require('method-override');
const studentRoutes = require('./routes/studentRoutes');

const app = express();
const PORT = 3000;

// Connect to MongoDB
mongoose.connect('mongodb://127.0.0.1:27017/studentsDB')
    .then(() => console.log('Connected to MongoDB: studentsDB'))
    .catch((error) => console.error('MongoDB connection error:', error));

// View engine
app.set('view engine', 'ejs');

// Middleware
app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(methodOverride('_method'));
app.use(express.static('public'));

// Routes
app.use('/', studentRoutes);

// Start server
app.listen(PORT, () => {
    console.log(`Server is running at http://localhost:${PORT}`);
});