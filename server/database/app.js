const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const path = require('path');

const app = express();
const port = process.env.PORT || 3030;

app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

const Reviews = require('./review');
const Dealerships = require('./dealership');

const mongoUrl = process.env.MONGO_URL || 'mongodb://mongo_db:27017/dealershipsDB';

mongoose.connect(mongoUrl)
  .then(async () => {
    console.log('Connected to MongoDB');
    const reviewCount = await Reviews.countDocuments();
    const dealerCount = await Dealerships.countDocuments();

    if (reviewCount === 0) {
      const data = require('./data/reviews.json');
      await Reviews.insertMany(data.reviews || []);
    }
    if (dealerCount === 0) {
      const data = require('./data/dealerships.json');
      await Dealerships.insertMany(data.dealerships || []);
    }
  })
  .catch(err => console.error('MongoDB connection error:', err.message));

app.get('/', (req, res) => res.send('Welcome to the Mongoose API'));

app.get('/fetchReviews', async (req, res) => {
  try { res.json(await Reviews.find().sort({ id: 1 })); }
  catch (e) { res.status(500).json({ error: 'Error fetching reviews' }); }
});

app.get('/fetchReviews/dealer/:id', async (req, res) => {
  try {
    const docs = await Reviews.find({ dealership: Number(req.params.id) }).sort({ id: -1 });
    res.json(docs);
  } catch (e) { res.status(500).json({ error: 'Error fetching dealer reviews' }); }
});

app.get('/fetchDealers', async (req, res) => {
  try { res.json(await Dealerships.find().sort({ id: 1 })); }
  catch (e) { res.status(500).json({ error: 'Error fetching dealerships' }); }
});

app.get('/fetchDealers/:state', async (req, res) => {
  try {
    const state = decodeURIComponent(req.params.state);
    const docs = state.toLowerCase() === 'all'
      ? await Dealerships.find()
      : await Dealerships.find({ state: new RegExp('^' + state + '$', 'i') });
    res.json(docs);
  } catch (e) { res.status(500).json({ error: 'Error fetching dealerships by state' }); }
});

app.get('/fetchDealer/:id', async (req, res) => {
  try {
    const dealer = await Dealerships.findOne({ id: Number(req.params.id) });
    res.json(dealer ? [dealer] : []);
  } catch (e) { res.status(500).json({ error: 'Error fetching dealership' }); }
});

app.post('/insert_review', async (req, res) => {
  try {
    const data = req.body;
    const latest = await Reviews.findOne().sort({ id: -1 });
    const newId = latest ? latest.id + 1 : 1;
    const review = new Reviews({
      id: newId,
      name: data.name,
      dealership: Number(data.dealership),
      review: data.review,
      purchase: data.purchase === true || data.purchase === 'true',
      purchase_date: data.purchase_date,
      car_make: data.car_make,
      car_model: data.car_model,
      car_year: Number(data.car_year)
    });
    res.json(await review.save());
  } catch (e) {
    console.error(e);
    res.status(400).json({ error: 'Error inserting review', detail: e.message });
  }
});

app.listen(port, '0.0.0.0', () => console.log(`Server is running on port ${port}`));
