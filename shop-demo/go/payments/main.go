package main

import (
	"encoding/json"
	"log"
	"net/http"
	"regexp"
	"strings"
	"time"
)

// ChargeRequest describes an incoming payment request.
type ChargeRequest struct {
	Amount   float64 `json:"amount"`
	Currency string  `json:"currency"`
	Token    string  `json:"token"`
}

// ChargeResponse is returned after a charge is processed.
type ChargeResponse struct {
	TransactionID string  `json:"transaction_id"`
	Amount        float64 `json:"amount"`
	Currency      string  `json:"currency"`
	Status        string  `json:"status"`
	CreatedAt     string  `json:"created_at"`
}

var currencyPattern = regexp.MustCompile(`^[A-Z]{3}$`)
var tokenPattern = regexp.MustCompile(`^tok_[A-Za-z0-9]{8,}$`)

// validate checks the business rules for a charge request.
func (c ChargeRequest) validate() []string {
	var errors []string
	if c.Amount <= 0 {
		errors = append(errors, "amount must be greater than zero")
	}
	if !currencyPattern.MatchString(c.Currency) {
		errors = append(errors, "currency must be a 3-letter ISO code")
	}
	if !tokenPattern.MatchString(c.Token) {
		errors = append(errors, "token must be a valid payment token")
	}
	return errors
}

// gateway is a stubbed payment gateway. No real network call is made.
func gateway(req ChargeRequest) (string, error) {
	id := "txn_" + strings.ToLower(time.Now().Format("20060102150405")) + "_stub"
	return id, nil
}

func chargeHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
		return
	}

	var req ChargeRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "invalid json body", http.StatusBadRequest)
		return
	}

	if problems := req.validate(); len(problems) > 0 {
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusBadRequest)
		json.NewEncoder(w).Encode(map[string]interface{}{
			"status": "rejected",
			"errors": problems,
		})
		return
	}

	transactionID, err := gateway(req)
	if err != nil {
		http.Error(w, "gateway error", http.StatusInternalServerError)
		return
	}

	resp := ChargeResponse{
		TransactionID: transactionID,
		Amount:        req.Amount,
		Currency:      req.Currency,
		Status:        "captured",
		CreatedAt:     time.Now().UTC().Format(time.RFC3339),
	}

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK)
	json.NewEncoder(w).Encode(resp)
}

func main() {
	http.HandleFunc("/charge", chargeHandler)
	addr := ":8080"
	log.Printf("payments microservice listening on %s", addr)
	if err := http.ListenAndServe(addr, nil); err != nil {
		log.Fatalf("server error: %v", err)
	}
}
