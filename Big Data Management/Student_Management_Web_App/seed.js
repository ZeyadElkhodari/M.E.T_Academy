const mongoose = require('mongoose');
const Student = require('./models/Student');

const sampleStudents = [
    { name: 'Ahmed Mohamed', email: 'ahmed.m@example.com', department: 'Computer Science', level: 3, GPA: 3.25 },
    { name: 'Ali Yasser', email: 'mariam.a@example.com', department: 'Information Systems', level: 2, GPA: 3.60 },
    { name: 'Omar Fathy', email: 'omar.h@example.com', department: 'Computer Science', level: 3, GPA: 2.95 },
    { name: 'Hassan Khaled', email: 'nour.k@example.com', department: 'Information Technology', level: 4, GPA: 3.80 },
    { name: 'Tarek Samir', email: 'youssef.s@example.com', department: 'Information Systems', level: 1, GPA: 3.10 }
];

async function seedDatabase() {
    try {
        await mongoose.connect('mongodb://127.0.0.1:27017/studentsDB');
        await Student.deleteMany({});
        await Student.insertMany(sampleStudents);
        console.log('5 sample students were added successfully.');
    } catch (error) {
        console.error('Seeding error:', error);
    } finally {
        await mongoose.disconnect();
    }
}

seedDatabase();