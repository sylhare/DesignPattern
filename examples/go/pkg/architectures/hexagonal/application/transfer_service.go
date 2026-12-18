package application

import (
	"context"
	"errors"

	"github.com/sylhare/DesignPattern/go/pkg/architectures/hexagonal/domain"
	"github.com/sylhare/DesignPattern/go/pkg/architectures/hexagonal/ports"
)

var (
	ErrSameAccount = errors.New("cannot transfer to the same account")
)

type TransferService struct {
	repo ports.AccountRepository
}

func NewTransferService(repo ports.AccountRepository) *TransferService {
	return &TransferService{repo: repo}
}

func (s *TransferService) Transfer(ctx context.Context, fromID, toID string, amount float64) error {
	if fromID == toID {
		return ErrSameAccount
	}
	if amount <= 0 {
		return domain.ErrInvalidAmount
	}

	fromAccount, err := s.repo.FindByID(ctx, fromID)
	if err != nil {
		return err
	}

	toAccount, err := s.repo.FindByID(ctx, toID)
	if err != nil {
		return err
	}

	if err := fromAccount.Withdraw(amount); err != nil {
		return err
	}

	if err := toAccount.Deposit(amount); err != nil {
		return err
	}

	if err := s.repo.Save(ctx, fromAccount); err != nil {
		return err
	}

	return s.repo.Save(ctx, toAccount)
}
