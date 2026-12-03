// Independent recomputation of eleven "looks true, then fails" guesses.
// Standard library only. Prints exactly one JSON object on stdout.
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"strconv"
)

// Every integer is emitted as a decimal string (docs/INDEPENDENT_PROTOCOL.md).
func s(v int) string { return strconv.Itoa(v) }

func ss(v []int) []string {
	out := make([]string, len(v))
	for i, x := range v {
		out[i] = strconv.Itoa(x)
	}
	return out
}

// found turns a "first index" result into a decimal string, or JSON null if
// the search limit was reached without finding anything (notFound = -1).
const notFound = -1

func found(v int) any {
	if v == notFound {
		return nil
	}
	return s(v)
}

// firstDiff returns the label of the first position where a and b differ.
// labels[i] is the n belonging to position i.
func firstDiff(a, b []int, firstLabel int) int {
	for i := range a {
		if a[i] != b[i] {
			return firstLabel + i
		}
	}
	return notFound
}

// omap is a JSON object with a fixed key order.
type omap struct {
	keys []string
	vals []string
}

func (o omap) MarshalJSON() ([]byte, error) {
	var buf bytes.Buffer
	buf.WriteByte('{')
	for i := range o.keys {
		if i > 0 {
			buf.WriteByte(',')
		}
		k, _ := json.Marshal(o.keys[i])
		v, _ := json.Marshal(o.vals[i])
		buf.Write(k)
		buf.WriteByte(':')
		buf.Write(v)
	}
	buf.WriteByte('}')
	return buf.Bytes(), nil
}

// field / obj: ordered JSON object with arbitrary values.
type field struct {
	k string
	v any
}
type obj []field

func (o obj) MarshalJSON() ([]byte, error) {
	var buf bytes.Buffer
	buf.WriteByte('{')
	for i, f := range o {
		if i > 0 {
			buf.WriteByte(',')
		}
		k, err := json.Marshal(f.k)
		if err != nil {
			return nil, err
		}
		v, err := json.Marshal(f.v)
		if err != nil {
			return nil, err
		}
		buf.Write(k)
		buf.WriteByte(':')
		buf.Write(v)
	}
	buf.WriteByte('}')
	return buf.Bytes(), nil
}

func main() {
	data := obj{
		{"ascent_catalan", itemAscent()},
		{"sandpile", itemSandpile()},
		{"rogers_ramanujan_mimic", itemRogersRamanujan()},
		{"rule154", itemRule154()},
		{"goebel", itemGoebel()},
		{"division_recurrence", itemDivisionRecurrence()},
		{"moore", itemMoore()},
		{"sigma_mod_12", itemSigmaMod12()},
		{"sigma_of_tau", itemSigmaOfTau()},
		{"nested_death", itemNestedDeath()},
		{"gcd_steps", itemGcdSteps()},
	}
	out, err := json.Marshal(obj{{"claim", "graveyard"}, {"data", data}})
	if err != nil {
		fmt.Fprintln(os.Stderr, "json:", err)
		os.Exit(1)
	}
	fmt.Println(string(out))
}

// debugf writes diagnostics to stderr only when GRAVEYARD_DEBUG is set.
func debugf(format string, a ...any) {
	if os.Getenv("GRAVEYARD_DEBUG") != "" {
		fmt.Fprintf(os.Stderr, format, a...)
	}
}
