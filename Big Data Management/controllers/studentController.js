const Student = require('../models/Student');

// Display all students
exports.getAllStudents = async (req, res) => {
    try {
        const students = await Student.find().sort({ name: 1 });
        res.render('index', { students });
    } catch (error) {
        res.status(500).send('Error loading students: ' + error.message);
    }
};

// Display the add student form
exports.showAddForm = (req, res) => {
    res.render('add');
};

// Save a new student
exports.addStudent = async (req, res) => {
    try {
        const { name, email, department, level, GPA } = req.body;
        await Student.create({
            name,
            email,
            department,
            level: level === '' ? undefined : Number(level),
            GPA: GPA === '' ? undefined : Number(GPA)
        });
        res.redirect('/');
    } catch (error) {
        res.status(400).send('Error adding student: ' + error.message);
    }
};

// Display the edit form with current student data
exports.showEditForm = async (req, res) => {
    try {
        const student = await Student.findById(req.params.id);
        if (!student) return res.status(404).send('Student not found');
        res.render('edit', { student });
    } catch (error) {
        res.status(400).send('Invalid student ID');
    }
};

// Update student information
exports.updateStudent = async (req, res) => {
    try {
        const { name, email, department, level, GPA } = req.body;
        await Student.findByIdAndUpdate(
            req.params.id,
            {
                name,
                email,
                department,
                level: level === '' ? undefined : Number(level),
                GPA: GPA === '' ? undefined : Number(GPA)
            },
            { new: true, runValidators: true }
        );
        res.redirect('/');
    } catch (error) {
        res.status(400).send('Error updating student: ' + error.message);
    }
};

// Delete a student
exports.deleteStudent = async (req, res) => {
    try {
        await Student.findByIdAndDelete(req.params.id);
        res.redirect('/');
    } catch (error) {
        res.status(400).send('Error deleting student: ' + error.message);
    }
};