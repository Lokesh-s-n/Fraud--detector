const express = require("express");
const router = express.Router();
const Transaction = require("../models/Transaction");

router.post("/", async (req, res) => {
  try {
    const txn = new Transaction(req.body);
    await txn.save();
    res.status(201).json({ message: "Transaction saved", txn });
  } catch (error) {
    res.status(500).json({ error: "Server Error" });
  }
});

module.exports = router;
