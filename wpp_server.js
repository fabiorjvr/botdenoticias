const wppconnect = require('@wppconnect-team/wppconnect');
const express = require('express');
const axios = require('axios');

const app = express();
app.use(express.json());

const PORT = 21465;
const WEBHOOK_URL = 'http://localhost:8000/webhook';
let clientSession = null;

// Start WPPConnect
wppconnect
    .create({
        session: 'newsbot',
        catchQR: (base64Qr, asciiQR) => {
            console.log(asciiQR); // Print QR to terminal
        },
        logQR: true,
        headless: false, // Open browser as requested
        devtools: false,
        useChrome: true,
        debug: false
    })
    .then((client) => {
        clientSession = client;
        console.log('[WPP] Client connected!');
        start(client);
    })
    .catch((error) => console.log(error));

function start(client) {
    // Listen for messages
    client.onMessage(async (message) => {
        if (message.body) {
            console.log(`[WPP] Message received from ${message.from}: ${message.body}`);
            try {
                await axios.post(WEBHOOK_URL, {
                    event: 'onMessage',
                    response: {
                        body: message.body,
                        from: message.from
                    }
                });
            } catch (error) {
                console.error('[WPP] Error sending webhook:', error.message);
            }
        }
    });
}

// API Endpoint to send messages
app.post('/api/newsbot/send-message', async (req, res) => {
    const { phone, message } = req.body;

    if (!clientSession) {
        return res.status(503).json({ error: 'Client not connected' });
    }

    try {
        const result = await clientSession.sendText(phone, message);
        res.json({ status: 'success', result });
    } catch (error) {
        console.error('[WPP] Error sending message:', error);
        res.status(500).json({ error: 'Failed to send message' });
    }
});

app.listen(PORT, () => {
    console.log(`[WPP] Server running on port ${PORT}`);
});
