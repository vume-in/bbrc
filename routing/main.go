package main

import (
	"embed"
	"encoding/csv"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"strings"

	"github.com/gorilla/mux"
)

//go:embed data.csv
var dataFile embed.FS

type RoutingInfo struct {
	BankCode      string
	BankName      string
	DistrictCode  string
	DistrictName  string
	BranchCode    string
	BranchName    string
	RoutingNumber string
}

type ResponseJSON struct {
	BANK     string `json:"BANK"`
	IFSC     string `json:"IFSC"`
	BRANCH   string `json:"BRANCH"`
	ADDRESS  string `json:"ADDRESS"`
	CONTACT  string `json:"CONTACT"`
	CITY     string `json:"CITY"`
	DISTRICT string `json:"DISTRICT"`
	STATE    string `json:"STATE"`
	RTGS     bool   `json:"RTGS"`
	BANKCODE string `json:"BANKCODE"`
}

var routingData map[string]RoutingInfo

func loadCSVFromEmbed() (map[string]RoutingInfo, error) {
	f, err := dataFile.Open("data.csv")
	if err != nil {
		return nil, err
	}
	defer f.Close()

	reader := csv.NewReader(f)
	records, err := reader.ReadAll()
	if err != nil {
		return nil, err
	}

	if len(records) < 2 {
		return nil, fmt.Errorf("CSV file has no data rows")
	}

	header := records[0]
	headerIndex := make(map[string]int)
	for i, col := range header {
		headerIndex[strings.TrimSpace(col)] = i
	}

	data := make(map[string]RoutingInfo)
	for _, row := range records[1:] {
		if len(row) < 7 {
			continue
		}
		info := RoutingInfo{
			BankCode:      strings.TrimSpace(row[headerIndex["BankCode"]]),
			BankName:      strings.TrimSpace(row[headerIndex["BankName"]]),
			DistrictCode:  strings.TrimSpace(row[headerIndex["DistrictCode"]]),
			DistrictName:  strings.TrimSpace(row[headerIndex["DistrictName"]]),
			BranchCode:    strings.TrimSpace(row[headerIndex["BranchCode"]]),
			BranchName:    strings.TrimSpace(row[headerIndex["BranchName"]]),
			RoutingNumber: strings.TrimSpace(row[headerIndex["RoutingNumber"]]),
		}

		data[info.RoutingNumber] = info
	}

	return data, nil
}

func getRoutingHandler(w http.ResponseWriter, r *http.Request) {
	vars := mux.Vars(r)
	routingNumber := vars["routingNumber"]

	info, ok := routingData[routingNumber]
	if !ok {
		w.WriteHeader(http.StatusNotFound)
		json.NewEncoder(w).Encode(map[string]string{"error": "Routing number not found"})
		return
	}

	resp := ResponseJSON{
		BANK:     info.BankName,
		IFSC:     info.RoutingNumber,
		BRANCH:   info.BranchName,
		ADDRESS:  "N/A",
		CONTACT:  "N/A",
		CITY:     "N/A",
		DISTRICT: info.DistrictName,
		STATE:    "N/A",
		RTGS:     false,
		BANKCODE: info.BankCode,
	}

	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(resp)
}

func main() {
	var err error
	routingData, err = loadCSVFromEmbed()
	if err != nil {
		log.Fatalf("Error loading embedded CSV: %v", err)
	}

	r := mux.NewRouter()
	r.HandleFunc("/{routingNumber}", getRoutingHandler).Methods("GET")

	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	addr := ":" + port
	fmt.Printf("Server starting at %s\n", addr)
	log.Fatal(http.ListenAndServe(addr, r))
}
