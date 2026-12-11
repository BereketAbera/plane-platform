// monitor-health probes only a caller-supplied HTTP endpoint and prints no body.
package main

import (
 "net/http"
 "os"
 "time"
)

func main() {
 if len(os.Args) != 2 { os.Exit(2) }
 client := &http.Client{Timeout: 4 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
 response, err := client.Get(os.Args[1])
 if err != nil { os.Exit(1) }
 defer response.Body.Close()
 if response.StatusCode != http.StatusOK { os.Exit(1) }
}
