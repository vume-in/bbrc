package main

import (
    "encoding/csv"
    "encoding/json"
    "fmt"
    "log"
    "net/http"
    "os"
    "strings"

    "github.com/gorilla/mux"
)

// RoutingInfo represents the data read from the CSV.
type RoutingInfo struct {
    BankCode      string
    BankName      string
    DistrictCode  string
    DistrictName  string
    BranchCode    string
    BranchName    string
    RoutingNumber string
}

// ResponseJSON matches the requested output JSON structure.
type ResponseJSON struct {
    BANK     string `json:"BANK"`
    IFSC     string `json:"IFSC"`
    BRANCH   string `json:"BRANCH"`
    BRANCHCODE   string `json:"BRANCHCODE"`
    ADDRESS  string `json:"ADDRESS"`
    CONTACT  string `json:"CONTACT"`
    CITY     string `json:"CITY"`
    DISTRICT string `json:"DISTRICT"`
    DISTRICTCODE string `json:"DISTRICTCODE"`
    STATE    string `json:"STATE"`
    RTGS     bool   `json:"RTGS"`
    BANKCODE string `json:"BANKCODE"`
}

var routingData map[string]RoutingInfo

func loadCSV(filePath string) (map[string]RoutingInfo, error) {
    f, err := os.Open(filePath)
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

    // Construct a response according to the sample JSON format with the requested logic:
    // IFSC = routingNumber
    resp := ResponseJSON{
        BANK:     info.BankName,
        IFSC:     info.RoutingNumber,
        BRANCH:   info.BranchName,
        BRANCHCODE:   info.BranchCode,
        ADDRESS:  "N/A",
        CONTACT:  "N/A",
        CITY:     "N/A",
        DISTRICT: info.DistrictName,
        DISTRICTCODE: info.DistrictCode,
        STATE:    "N/A",
        RTGS:     false,
        BANKCODE: info.BankCode,
    }

    w.Header().Set("Content-Type", "application/json")
    json.NewEncoder(w).Encode(resp)
}

func main() {
    var err error
    routingData, err = loadCSV("data.csv") // Change to your CSV path if needed
    if err != nil {
        log.Fatalf("Error loading CSV: %v", err)
    }

    r := mux.NewRouter()
    r.HandleFunc("/routing/{routingNumber}", getRoutingHandler).Methods("GET")

    fmt.Println("Server starting at :8080")
    log.Fatal(http.ListenAndServe(":8080", r))
}
